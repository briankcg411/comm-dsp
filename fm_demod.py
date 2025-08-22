
from scipy.fft import fft, ifft, fftfreq
from scipy import signal
import matplotlib.pyplot as plt
import numpy as np
from symbol_sync import sync

fs = 25e3
center_freq = 99.5e6
# fm_capture = "baseband_101858200Hz_08-22-26_16-08-2025.wav"
# fm_capture = "baseband_90191800Hz_09-44-21_16-08-2025.wav"
# fm_capture = "baseband_90191800Hz_09-38-26_17-08-2025.wav"
fm_capture = "fm_rds_250k_1Msamples.iq"

N = 4096
T = 1.0 / fs

# data = np.fromfile(fm_capture, dtype=np.uint32)
fm_samples = np.fromfile(fm_capture, dtype=np.complex64)

# num_sec_recording = (1/fs) * len(fm_samples);

# data = data - (sum(data)/len(data))

# Shorten data to 1 second
fm_samples = np.array(fm_samples[:int(len(fm_samples)/4)])

# Demodulate FM signal
demod_samples = 0.5 * np.angle(fm_samples[0:-1] * np.conj(fm_samples[1:])) # see https://wiki.gnuradio.org/index.php/Quadrature_Demod

yf = fft(demod_samples)
# xf = fftfreq(M, Td)[:M//2]
# plt.plot(np.abs(yf[0:N//2]))
# plt.plot(np.abs(fm_samples[0:N//2]))
# plt.plot(fm_samples)
# plt.show()

# Remove DC offset
# dc_offset = np.mean(data_short)

# Freq shift
N = len(demod_samples)
f_o = -57e3 # amount we need to shift by
t = np.arange(N)/fs # time vector
rds_samples = demod_samples * np.exp(2j*np.pi*f_o*t) # down shift

# yf = fft(rds_samples)
# xf = fftfreq(M, Td)[:M//2]
# plt.plot(t, np.abs(yf))
# plt.plot(np.abs(fm_samples[0:N//2]))
# plt.plot(fm_samples)
# plt.show()


# print(f'offset = {dc_offset}')
# data_short_no_dc = data_short - dc_offset
# print(len(data_short_no_dc))

taps = signal.firwin(numtaps=101, cutoff=7.5e3, fs=fs)
filtered_samples = np.convolve(rds_samples, taps, 'valid')

# yf = fft(filtered_samples)
# xf = fftfreq(M, Td)[:M//2]
# plt.plot(np.abs(yf))
# plt.plot(np.abs(fm_samples[0:N//2]))
# plt.plot(fm_samples)
# plt.show()

q = 4  # Decimation factor (downsample by 10), new fs = 25Khz
decimated_samples = filtered_samples[::10]
fs = 25e3

# yf = fft(decimated_samples)
# xf = fftfreq(M, Td)[:M//2]
# plt.plot(np.abs(yf))
# plt.plot(np.abs(fm_samples[0:N//2]))
# plt.plot(fm_samples)
# plt.show()

# Resample from 25Khz to 19kHz to obtain whole number of samples. BPSK data rate is 1.1875 Ksym/sec or Khz
# 25Khz/1.1875Khz = 21.05 samples/symbol vs 19Khz/1.1875khz = 16 samples/symbol
resampled = signal.resample_poly(decimated_samples, 19, 25) # up, down
sample_rate = 19e3

sync_samples = sync(resampled, 16)

yf = fft(sync_samples)
# xf = fftfreq(M, Td)[:M//2]
plt.plot(np.abs(yf))
# plt.plot(np.abs(fm_samples[0:N//2]))
# plt.plot(fm_samples)
plt.show()

exit(0)

y_decimated_fir = signal.decimate(data_short_no_dc, q, ftype='fir')

t = np.linspace(0, 1, int(fs/q), endpoint=False)
sin_57k = np.sin(2 * np.pi * 57000 * t)

print(len(y_decimated_fir))
print(len(sin_57k))
bpsk = sin_57k[:len(y_decimated_fir)] * y_decimated_fir

# 228ksps, at 57Khz -> 4 samples/symbol
# RDS symbol rate = 1187.5 sym/sec
# 

# print(data_short)
# exit(1)

# x = np.linspace(0.0, N*T, N, endpoint=False)
# data_short = np.sin(50.0 * 2.0*np.pi*x) + 0.5*np.sin(80.0 * 2.0*np.pi*x)

M = int(N/q)
Td = T/q
yf = fft(bpsk)
xf = fftfreq(M, Td)[:M//2]

plt.plot(xf, 2.0/M * np.abs(yf[0:M//2]))
# plt.plot(data_short)
plt.grid()
plt.show()
    