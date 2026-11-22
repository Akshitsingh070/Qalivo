"""
Custom Dataset Loader
Loads consented handwriting samples from the handwriting-dataset directory.
Guarantees strict writer-level partitioning to prevent data leakage across splits.
"""
import os
import json
import csv
from pathlib import Path
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass

try:
    import torch
    from torch.utils.data import Dataset
    from PIL import Image
    TORCH_AVAILABLE = True
except ImportError:
    TORCH_AVAILABLE = False
    class Dataset:
        pass


@dataclass
class HandwritingAnnotation:
    writer_id: str
    image_path: str
    text: str
    style: str
    language: str


class QalivoHandwritingDataset(Dataset if TORCH_AVAILABLE else object):
    """
    Dataset class for consented handwriting line samples.
    
    Directory Structure:
        handwriting-dataset/
            writer_001/
                images/
                    line_001.png
                annotations.json
            metadata.csv
    """

    def __init__(
        self,
        dataset_root: str = "handwriting-dataset",
        split: str = "train",  # train | val | test
        transform=None,
        max_text_len: int = 100,
        image_height: int = 64,
    ):
        self.root = Path(dataset_root)
        self.split = split
        self.transform = transform
        self.max_text_len = max_text_len
        self.image_height = image_height
        self.samples: List[HandwritingAnnotation] = []
        self.writers: List[str] = []
        self._load()

    def _load(self):
        if not self.root.exists():
            return

        meta_path = self.root / "metadata.csv"
        all_writers = []
        if meta_path.exists():
            with open(meta_path, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                all_writers = [row["writer_id"] for row in reader if row.get("commercial_use_ok", "false").lower() == "true"]
        else:
            all_writers = sorted([d.name for d in self.root.iterdir() if d.is_dir() and d.name.startswith("writer_")])

        all_writers = sorted(all_writers)
        n = len(all_writers)
        if n == 0:
            return

        # 70% train / 15% val / 15% test writer-level split (avoids writer leakage)
        train_end = max(1, int(0.70 * n))
        val_end = max(train_end + 1, int(0.85 * n)) if n > 2 else n

        splits = {
            "train": all_writers[:train_end],
            "val": all_writers[train_end:val_end],
            "test": all_writers[val_end:],
        }
        self.writers = splits.get(self.split, all_writers)

        for w_id in self.writers:
            ann_file = self.root / w_id / "annotations.json"
            if not ann_file.exists():
                continue

            try:
                with open(ann_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                if isinstance(data, dict):
                    data = [data]
                for item in data:
                    img_path = self.root / w_id / "images" / item.get("image", "")
                    if img_path.exists():
                        self.samples.append(HandwritingAnnotation(
                            writer_id=item.get("writer_id", w_id),
                            image_path=str(img_path),
                            text=item.get("text", ""),
                            style=item.get("style", "neat"),
                            language=item.get("language", "en"),
                        ))
            except Exception:
                pass

    def __len__(self) -> int:
        return len(self.samples)

    def __getitem__(self, idx: int) -> Dict:
        if not TORCH_AVAILABLE:
            raise RuntimeError("PyTorch is required for dataset loading.")

        sample = self.samples[idx]
        img = Image.open(sample.image_path).convert("L")
        w, h = img.size
        new_w = max(16, int(w * self.image_height / h))
        img = img.resize((new_w, self.image_height), Image.LANCZOS)

        if self.transform:
            img_tensor = self.transform(img)
        else:
            import torchvision.transforms.functional as TF
            img_tensor = TF.to_tensor(img)

        return {
            "image": img_tensor,
            "text": sample.text[:self.max_text_len],
            "writer_id": sample.writer_id,
            "style": sample.style,
        }
