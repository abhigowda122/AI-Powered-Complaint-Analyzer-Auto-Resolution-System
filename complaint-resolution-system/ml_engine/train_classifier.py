"""
Train Complaint Classification Model
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score
from transformers import (
    AutoTokenizer,
    AutoModelForSequenceClassification,
    TrainingArguments,
    Trainer
)
import torch
from datasets import Dataset

# Configuration
MODEL_NAME = "bert-base-uncased"
OUTPUT_DIR = "./trained_models/classifier"
MAX_LENGTH = 512
BATCH_SIZE = 16
EPOCHS = 3

# Categories
CATEGORIES = [
    "Electricity", "Water Supply", "Road & Infrastructure",
    "Delivery Issue", "Product Defect", "Fraud & Scam",
    "Payment Issue", "Service Delay", "Customer Support",
    "Refund Request", "Quality Issue", "Safety Concern",
    "Privacy Violation", "Technical Issue", "Other"
]

def load_data(filepath):
    """Load training data"""
    df = pd.read_csv(filepath)
    print(f"Loaded {len(df)} samples")
    return df

def prepare_dataset(df, tokenizer):
    """Prepare dataset for training"""
    # Encode labels
    label2id = {label: idx for idx, label in enumerate(CATEGORIES)}
    df['label'] = df['category'].map(label2id)
    
    # Tokenize
    def tokenize_function(examples):
        return tokenizer(
            examples['text'],
            padding='max_length',
            truncation=True,
            max_length=MAX_LENGTH
        )
    
    # Convert to HuggingFace dataset
    dataset = Dataset.from_pandas(df[['text', 'label']])
    tokenized_dataset = dataset.map(tokenize_function, batched=True)
    
    return tokenized_dataset

def train_model():
    """Train the classification model"""
    print("🚀 Starting model training...")
    
    # Load data
    df = load_data('dataset/complaints.csv')
    
    # Split data
    train_df, val_df = train_test_split(df, test_size=0.2, random_state=42)
    
    # Load tokenizer
    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
    
    # Prepare datasets
    train_dataset = prepare_dataset(train_df, tokenizer)
    val_dataset = prepare_dataset(val_df, tokenizer)
    
    # Load model
    model = AutoModelForSequenceClassification.from_pretrained(
        MODEL_NAME,
        num_labels=len(CATEGORIES)
    )
    
    # Training arguments
    training_args = TrainingArguments(
        output_dir=OUTPUT_DIR,
        evaluation_strategy="epoch",
        save_strategy="epoch",
        learning_rate=2e-5,
        per_device_train_batch_size=BATCH_SIZE,
        per_device_eval_batch_size=BATCH_SIZE,
        num_train_epochs=EPOCHS,
        weight_decay=0.01,
        load_best_model_at_end=True,
        logging_dir='./logs',
    )
    
    # Trainer
    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=train_dataset,
        eval_dataset=val_dataset,
        tokenizer=tokenizer,
    )
    
    # Train
    print("🏋️ Training model...")
    trainer.train()
    
    # Evaluate
    print("📊 Evaluating model...")
    eval_results = trainer.evaluate()
    print(f"Validation accuracy: {eval_results['eval_accuracy']:.4f}")
    
    # Save model
    model.save_pretrained(OUTPUT_DIR)
    tokenizer.save_pretrained(OUTPUT_DIR)
    print(f"✅ Model saved to {OUTPUT_DIR}")

if __name__ == "__main__":
    train_model()
