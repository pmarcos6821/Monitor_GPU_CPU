import tkinter as tk
import psutil
import cpuinfo
import subprocess
import wmi

def get_cpu_temp_wmi():
    try:
        w = wmi.WMI(namespace="root\\OpenHardwareMonitor")
        sensors = w.Sensor()
        for sensor in sensors:
            if sensor.SensorType == 'Temperature' and 'CPU Package' in sensor.Name:
                return f"{sensor.Value:.1f} °C"
        return "N/D"
    except:
        return "N/D"

def get_gpu_info():
    try:
        output = subprocess.check_output(
            "nvidia-smi --query-gpu=name,clocks.gr,temperature.gpu --format=csv,noheader,nounits",
            shell=True
        )
        data = output.decode().strip().split(", ")
        return {
            "gpu_name": data[0],
            "gpu_clock": f"{data[1]} MHz",
            "gpu_temp": f"{data[2]} °C"
        }
    except:
        return {
            "gpu_name": "N/D",
            "gpu_clock": "N/D",
            "gpu_temp": "N/D"
        }

def get_top_gpu_process():
    try:
        output = subprocess.check_output(
            "nvidia-smi --query-compute-apps=pid,process_name,used_memory --format=csv,noheader,nounits",
            shell=True
        )
        lines = output.decode().strip().split("\n")
        if lines and lines[0]:
            pid, name, mem = lines[0].split(", ")
            return f"{name} (PID {pid}, {mem} MB)"
        else:
            return "Nenhum processo ativo"
    except:
        return "N/D"

def get_system_info():
    info = {}

    # CPU Info
    cpu = cpuinfo.get_cpu_info()
    info['cpu_name'] = cpu['brand_raw']
    info['cpu_freq'] = f"{psutil.cpu_freq().current:.2f} MHz"
    info['cpu_temp'] = get_cpu_temp_wmi()

    # Processo que mais consome CPU
    cpu_count = psutil.cpu_count()
    processes = [(p.info['name'], p.info['cpu_percent']) for p in psutil.process_iter(['name', 'cpu_percent'])]
    top_cpu = max(processes, key=lambda x: x[1], default=("N/D", 0))
    normalized = top_cpu[1] / cpu_count
    info['top_cpu_proc'] = f"{top_cpu[0]} ({normalized:.1f}%)"

    # GPU Info
    gpu_info = get_gpu_info()
    info.update(gpu_info)
    info['top_gpu_proc'] = get_top_gpu_process()

    return info

def update_labels():
    info = get_system_info()
    cpu_label.config(text=f"CPU: {info['cpu_name']}")
    cpu_freq_label.config(text=f"Clock CPU: {info['cpu_freq']}")
    cpu_temp_label.config(text=f"Temp CPU: {info['cpu_temp']}")
    top_cpu_label.config(text=f"Mais usa CPU: {info['top_cpu_proc']}")

    gpu_label.config(text=f"GPU: {info['gpu_name']}")
    gpu_clock_label.config(text=f"Clock GPU: {info['gpu_clock']}")
    gpu_temp_label.config(text=f"Temp GPU: {info['gpu_temp']}")
    top_gpu_label.config(text=f"Mais usa GPU: {info['top_gpu_proc']}")

    root.after(3000, update_labels)

# Interface Gráfica
root = tk.Tk()
root.title("Monitor de Sistema")
root.geometry("420x280")

cpu_label = tk.Label(root, text="CPU:", font=("Arial", 10))
cpu_label.pack()
cpu_freq_label = tk.Label(root, text="Clock CPU:", font=("Arial", 10))
cpu_freq_label.pack()
cpu_temp_label = tk.Label(root, text="Temp CPU:", font=("Arial", 10))
cpu_temp_label.pack()
top_cpu_label = tk.Label(root, text="Mais usa CPU:", font=("Arial", 10))
top_cpu_label.pack()

gpu_label = tk.Label(root, text="GPU:", font=("Arial", 10))
gpu_label.pack()
gpu_clock_label = tk.Label(root, text="Clock GPU:", font=("Arial", 10))
gpu_clock_label.pack()
gpu_temp_label = tk.Label(root, text="Temp GPU:", font=("Arial", 10))
gpu_temp_label.pack()
top_gpu_label = tk.Label(root, text="Mais usa GPU:", font=("Arial", 10))
top_gpu_label.pack()

update_labels()
root.mainloop()