import os
import shutil
import subprocess
import psutil
from app.config import settings

class GPUManager:
    def __init__(self):
        self.has_gpu = self._detect_gpu()
        self.cpu_count = psutil.cpu_count(logical=True) or 2
        self.physical_cpu = psutil.cpu_count(logical=False) or 1
        self.total_ram_gb = round(psutil.virtual_memory().total / (1024**3), 1)
        self.tier = self._compute_tier()

    def _detect_gpu(self):
        if shutil.which("nvidia-smi") is None:
            return False
        try:
            r = subprocess.run(["nvidia-smi", "--query-gpu=name", "--format=csv,noheader"],
                               capture_output=True, text=True, timeout=5)
            return r.returncode == 0 and bool(r.stdout.strip())
        except Exception:
            return False

    def _compute_tier(self):
        # Manual override
        if settings.TIER_OVERRIDE in ("low", "mid", "high"):
            return settings.TIER_OVERRIDE
        if self.has_gpu:
            return "high"
        if self.cpu_count >= 6 and self.total_ram_gb >= 16:
            return "mid"
        if self.cpu_count >= 4 and self.total_ram_gb >= 8:
            return "mid"
        return "low"

    def gpu_info(self):
        if not self.has_gpu:
            return None
        try:
            r = subprocess.run([
                "nvidia-smi",
                "--query-gpu=name,memory.total,memory.used,memory.free,temperature.gpu,utilization.gpu,power.draw",
                "--format=csv,noheader,nounits"
            ], capture_output=True, text=True, timeout=5)
            if r.returncode != 0:
                return None
            parts = [p.strip() for p in r.stdout.strip().split(",")]
            return {
                "name": parts[0],
                "memory_total_mb": float(parts[1]),
                "memory_used_mb": float(parts[2]),
                "memory_free_mb": float(parts[3]),
                "temperature_c": float(parts[4]),
                "utilization_pct": float(parts[5]),
                "power_w": float(parts[6]) if parts[6] not in ("N/A", "") else 0,
            }
        except Exception:
            return None

    def system_info(self):
        vm = psutil.virtual_memory()
        du = psutil.disk_usage(str(settings.DATA_DIR))
        return {
            "cpu_count": self.cpu_count,
            "physical_cpu": self.physical_cpu,
            "cpu_percent": psutil.cpu_percent(interval=0.1),
            "cpu_per_core": psutil.cpu_percent(interval=0.1, percpu=True),
            "ram_total_gb": round(vm.total / (1024**3), 2),
            "ram_used_gb": round(vm.used / (1024**3), 2),
            "ram_percent": vm.percent,
            "disk_total_gb": round(du.total / (1024**3), 2),
            "disk_used_gb": round(du.used / (1024**3), 2),
            "disk_percent": du.percent,
            "tier": self.tier,
            "has_gpu": self.has_gpu,
            "gpu": self.gpu_info(),
        }

gpu_manager = GPUManager()
