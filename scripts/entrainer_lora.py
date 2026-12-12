"""Fine-tuning LoRA sur SmolLM2-360M-Instruct pour la sortie JSON structurée (Lot 3)."""
import inspect
import json
import os
import time
import matplotlib.pyplot as plt
import torch
from datasets import Dataset
from peft import LoraConfig
from transformers import AutoModelForCausalLM, AutoTokenizer, set_seed
from trl import SFTConfig, SFTTrainer

MODELE_ID = "HuggingFaceTB/SmolLM2-360M-Instruct"
SORTIE_ADAPTATEUR = "sorties_lora/smollm2-360m-json"
FICHIER_RESULTATS = "resultats/format.jsonl"
FICHIER_FIGURE = "figures/lora_perte.png"


def charger_jsonl(chemin):
    with open(chemin, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def evaluer_modele(model, tokenizer, test_data, config_nom, device):
    model.eval()
    resultats = []
    valides = 0
    t0 = time.time()
    for i, ex in enumerate(test_data, 1):
        prompt_msgs = [m for m in ex["messages"] if m["role"] != "assistant"]
        texte_prompt = tokenizer.apply_chat_template(
            prompt_msgs, tokenize=False, add_generation_prompt=True
        )
        inputs = tokenizer(texte_prompt, return_tensors="pt").to(device)
        with torch.no_grad():
            out = model.generate(
                **inputs,
                max_new_tokens=110,
                do_sample=False,
                pad_token_id=tokenizer.eos_token_id,
            )
        gen_ids = out[0][inputs["input_ids"].shape[1]:]
        sortie = tokenizer.decode(gen_ids, skip_special_tokens=True).strip()
        try:
            obj = json.loads(sortie)
            if isinstance(obj, dict) and {"reponse", "symboles", "code"}.issubset(obj) and isinstance(obj["symboles"], list):
                valides += 1
        except Exception:
            pass
        resultats.append({"id": ex["id"], "config": config_nom, "sortie": sortie})
        if i % 10 == 0 or i == len(test_data):
            print(f"  [{config_nom}] {i}/{len(test_data)} évalués ({time.time() - t0:.1f}s) - JSON valides : {valides}/{i}")
    return resultats


def tracer_perte(log_history, chemin_fig):
    etapes, pertes = [], []
    for entry in log_history:
        if "loss" in entry and "step" in entry:
            etapes.append(entry["step"])
            pertes.append(entry["loss"])
    os.makedirs(os.path.dirname(chemin_fig), exist_ok=True)
    plt.figure(figsize=(7, 4))
    plt.plot(etapes, pertes, marker="o", linewidth=1.8, color="#1f77b4")
    plt.title("Courbe de perte d'entraînement LoRA (SmolLM2-360M-Instruct, r=8)")
    plt.xlabel("Étape d'optimisation (step)")
    plt.ylabel("Perte d'entropie croisée (train loss)")
    plt.grid(True, linestyle="--", alpha=0.5)
    plt.tight_layout()
    plt.savefig(chemin_fig, dpi=150)
    plt.close()
    print(f"Courbe de perte enregistrée dans {chemin_fig} (perte initiale={pertes[0]:.3f} -> finale={pertes[-1]:.3f})")


def main():
    set_seed(42)
    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"Matériel détecté : {device.upper()} | Modèle : {MODELE_ID}")

    train_data = charger_jsonl("data/lora/train.jsonl")
    test_data = charger_jsonl("data/lora/test.jsonl")

    tokenizer = AutoTokenizer.from_pretrained(MODELE_ID)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    dtype = torch.float16 if device == "cuda" else torch.float32
    base_model = AutoModelForCausalLM.from_pretrained(MODELE_ID, torch_dtype=dtype).to(device)

    print("\n=== 1. Évaluation AVANT LoRA (30 exemples de test) ===")
    res_avant = evaluer_modele(base_model, tokenizer, test_data, "1_avant_lora", device)

    print("\n=== 2. Entraînement LoRA (r=8, seq=256, 3 époques) ===")
    peft_config = LoraConfig(
        r=8,
        lora_alpha=16,
        lora_dropout=0.05,
        bias="none",
        task_type="CAUSAL_LM",
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj"],
    )

    ds_train = Dataset.from_list([{"messages": x["messages"]} for x in train_data])

    cfg_params = inspect.signature(SFTConfig.__init__).parameters
    cfg_kwargs = dict(
        output_dir=SORTIE_ADAPTATEUR,
        num_train_epochs=2,
        per_device_train_batch_size=4,
        gradient_accumulation_steps=2,
        learning_rate=2e-4,
        logging_steps=5,
        save_strategy="no",
        seed=42,
        report_to="none",
        fp16=(device == "cuda"),
        bf16=False,
    )
    if "use_cpu" in cfg_params:
        cfg_kwargs["use_cpu"] = (device == "cpu")
    if "max_length" in cfg_params:
        cfg_kwargs["max_length"] = 256
    elif "max_seq_length" in cfg_params:
        cfg_kwargs["max_seq_length"] = 256

    sft_args = SFTConfig(**cfg_kwargs)

    trainer_params = inspect.signature(SFTTrainer.__init__).parameters
    trainer_kwargs = dict(
        model=base_model,
        args=sft_args,
        train_dataset=ds_train,
        peft_config=peft_config,
    )
    if "processing_class" in trainer_params:
        trainer_kwargs["processing_class"] = tokenizer
    else:
        trainer_kwargs["tokenizer"] = tokenizer

    trainer = SFTTrainer(**trainer_kwargs)
    t_train = time.time()
    trainer.train()
    print(f"Entraînement terminé en {(time.time() - t_train) / 60:.1f} min.")

    trainer.save_model(SORTIE_ADAPTATEUR)
    tracer_perte(trainer.state.log_history, FICHIER_FIGURE)

    print("\n=== 3. Évaluation APRÈS LoRA (30 exemples de test) ===")
    res_apres = evaluer_modele(trainer.model, tokenizer, test_data, "2_apres_lora", device)

    os.makedirs("resultats", exist_ok=True)
    with open(FICHIER_RESULTATS, "w", encoding="utf-8") as f:
        for r in res_avant + res_apres:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"\nRésultats écrits dans {FICHIER_RESULTATS}")


if __name__ == "__main__":
    main()
