import math
import numpy as np
import matplotlib.pyplot as plt
import tkinter as tk
from tkinter import filedialog, messagebox
import os

class TaskPage4(tk.Frame):
    def __init__(self, parent, task_name):
        super().__init__(parent, bg="#FFFFFF")
        self.task_name = task_name
        self.signal = None

        title_label = tk.Label(self, text=task_name, font=("Helvetica", 24, "bold"), bg="#FFFFFF")
        title_label.pack(pady=20)

        load_button = tk.Button(self, text="Load Signal", command=self.load_signal, font=("Helvetica", 14), bg="#3498DB", fg="#FFFFFF")
        load_button.pack(pady=20)

        self.frame_analysis = tk.Frame(self, bg="#FFFFFF")
        self.frame_analysis.pack(pady=10)

        self.label_freq = tk.Label(self.frame_analysis, text="Enter Sampling Frequency (Hz):")
        self.label_freq.pack(side=tk.LEFT)

        self.freq_entry = tk.Entry(self.frame_analysis)
        self.freq_entry.pack(side=tk.LEFT)

        self.analyze_button = tk.Button(self.frame_analysis, text="Analyze", command=self.analyze_signal)
        self.analyze_button.pack(side=tk.LEFT)

        self.plot_frame = tk.Frame(self, bg="#FFFFFF")
        self.plot_frame.pack(pady=10)

    def load_signal(self):
        file_path = filedialog.askopenfilename(title="Open Signal File", filetypes=[("Text Files", "*.txt")])
        if file_path:
            try:
                with open(file_path, 'r') as file:
                    signal_lines = file.readlines()

                N1 = int(signal_lines[2].strip())
                data_lines = signal_lines[3:3 + N1]
                self.signal = np.array([float(line.split()[1]) for line in data_lines])

                if len(self.signal) == 0:
                    raise ValueError("Loaded signal is empty.")

                messagebox.showinfo("Success", "Signal loaded successfully!")

            except Exception as e:
                messagebox.showerror("Error", f"Failed to load signal: {e}")

    def analyze_signal(self):
        if self.signal is None:
            messagebox.showwarning("Warning", "Please load a signal file first.")
            return
        try:
            self.sampling_freq = float(self.freq_entry.get())
            if self.sampling_freq <= 0:
                raise ValueError("Sampling frequency must be positive.")
        except ValueError:
            messagebox.showerror("Error", "Invalid sampling frequency.")
            return

        freqs, amplitude, phase = self.apply_dft()

        self.plot_results(freqs, amplitude, phase)

        self.save_output_signal(freqs, amplitude, phase)

        if not os.path.exists("Output_Signal_DFT_A_Amplitude.txt"):
            messagebox.showerror("Error", "Output signal file not found for comparison.")
            return

        result_message = SignalSamplesAreEqual("Output_Signal_DFT_A_Amplitude.txt", freqs, amplitude)
        messagebox.showinfo("Test Results", f"{result_message}\n")

    def apply_dft(self):
        N = len(self.signal)
        dft_real = []
        dft_imag = []

        for k in range(N):
            real_part = 0
            imag_part = 0
            for n in range(N):
                angle = 2 * math.pi * k * n / N
                real_part += self.signal[n] * math.cos(angle)
                imag_part -= self.signal[n] * math.sin(angle)

            dft_real.append(real_part)
            dft_imag.append(imag_part)


        amplitude = [math.sqrt(dft_real[k]**2 + dft_imag[k]**2) / N for k in range(N)]
        phase = [math.atan2(dft_imag[k], dft_real[k]) for k in range(N)]

        freqs = [k * self.sampling_freq / N for k in range(N)]

        half_N = N // 2
        return freqs[:half_N], amplitude[:half_N], phase[:half_N]

    def plot_results(self, freqs, amplitude, phase):
        plt.figure(figsize=(12, 8))

        plt.subplot(2, 1, 1)
        plt.stem(freqs, amplitude, basefmt=" ", linefmt='b-', markerfmt='bo')
        plt.title('Frequency vs Amplitude')
        plt.xlabel('Frequency (Hz)')
        plt.ylabel('Amplitude')
        plt.grid(True)
        plt.xlim(0, max(freqs))

        plt.subplot(2, 1, 2)
        plt.stem(freqs, phase, basefmt=" ", linefmt='b-', markerfmt='bo')
        plt.title('Frequency vs Phase (Radians)')
        plt.xlabel('Frequency (Hz)')
        plt.ylabel('Phase (Radians)')
        plt.grid(True)
        plt.xlim(0, max(freqs))


        plt.ylim(-np.pi, np.pi)
        plt.yticks(np.arange(-np.pi, np.pi + 0.1, np.pi/2),
                   [r'-$\pi$', r'-$\frac{\pi}{2}$', '0', r'$\frac{\pi}{2}$', r'$\pi$'])

        plt.tight_layout()
        plt.show()

    def save_output_signal(self, indices, amplitude_samples, phase_samples):
        output_dir = os.path.dirname(__file__)  # Save in script's directory
        amplitude_file = os.path.join(output_dir, "Output_Signal_DFT_A_Amplitude.txt")
        phase_file = os.path.join(output_dir, "Output_Signal_DFT_A_Phase.txt")

        with open(amplitude_file, "w") as f:
            for index, sample in zip(indices, amplitude_samples):
                f.write(f"{index:.10f} {sample:.10f}\n")

        with open(phase_file, "w") as f:
            for index, sample in zip(indices, phase_samples):
                f.write(f"{index:.10f} {sample:.10f}\n")


def SignalSamplesAreEqual(file_name, indices, samples):
    expected_indices = []
    expected_samples = []
    try:
        with open(file_name, 'r') as f:
            for _ in range(4):  # Skip the first four lines
                f.readline()
            line = f.readline()
            while line:
                L = line.strip()
                if len(L.split(' ')) == 2:
                    L = line.split(' ')
                    V1 = float(L[0])  # Read frequency
                    V2 = float(L[1])  # Read amplitude or phase
                    expected_indices.append(V1)
                    expected_samples.append(V2)
                    line = f.readline()
                else:
                    break

        if len(expected_samples) != len(samples):
            return "Test case failed: your signal has a different length from the expected one."

        for i in range(len(expected_samples)):
            if abs(samples[i] - expected_samples[i]) >= 0.01:
                return "Test case failed: your signal has different values from the expected one."

        return "Test case passed successfully."

    except FileNotFoundError:
        return f"Error: The file '{file_name}' was not found."
if __name__ == "__main__":
    root = tk.Tk()
    root.title("Signal Analysis Application")
    TaskPage4(root, "Signal Analysis Tool").pack(fill="both", expand=True)
    root.mainloop()