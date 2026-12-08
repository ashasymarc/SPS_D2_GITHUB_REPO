"""Core SPS algorithms, float64-compatible reference implementation."""
from __future__ import annotations
import math
import numpy as np


def _vec(x, name="x"):
    a = np.asarray(x, dtype=np.float64)
    if a.ndim != 1:
        raise ValueError(f"{name} must be one-dimensional")
    if not np.all(np.isfinite(a)):
        raise ValueError(f"{name} must contain only finite values")
    return a


def add(x, z):
    x, z = _vec(x, "x"), _vec(z, "z")
    if len(x) != len(z): raise ValueError("length mismatch")
    return x + z


def subtract(x, z):
    x, z = _vec(x, "x"), _vec(z, "z")
    if len(x) != len(z): raise ValueError("length mismatch")
    return x - z


def multiply(x, z):
    x, z = _vec(x, "x"), _vec(z, "z")
    if len(x) != len(z): raise ValueError("length mismatch")
    return x * z


def convolve_full(x, h):
    """Linear convolution with zero extension; output length N+M-1."""
    x, h = _vec(x, "x"), _vec(h, "h")
    if len(x) == 0 or len(h) == 0: return np.array([], dtype=np.float64)
    y = np.zeros(len(x) + len(h) - 1, dtype=np.float64)
    for n in range(len(y)):
        for k in range(len(h)):
            j = n-k
            if 0 <= j < len(x): y[n] += x[j] * h[k]
    return y


def fir_causal(x, b):
    """Causal FIR, zero initial state; output has same length as input."""
    x, b = _vec(x, "x"), _vec(b, "b")
    y = np.zeros(len(x), dtype=np.float64)
    for n in range(len(x)):
        for k in range(min(len(b), n+1)):
            y[n] += b[k] * x[n-k]
    return y


def dft(x):
    """Unnormalised forward DFT, negative exponential convention."""
    x = _vec(x)
    n = len(x)
    if n == 0: return np.array([], dtype=np.complex128)
    return np.array([sum(x[j] * np.exp(-2j*np.pi*k*j/n) for j in range(n)) for k in range(n)])


def idft(X):
    X = np.asarray(X, dtype=np.complex128)
    if X.ndim != 1: raise ValueError("X must be one-dimensional")
    if not np.all(np.isfinite(X.real)) or not np.all(np.isfinite(X.imag)):
        raise ValueError("X must contain only finite values")
    n = len(X)
    if n == 0: return np.array([], dtype=np.complex128)
    return np.array([sum(X[k] * np.exp(2j*np.pi*k*j/n) for k in range(n))/n for j in range(n)])


def parseval_time_energy(x):
    x = _vec(x)
    return float(np.sum(x*x))


def parseval_frequency_energy(x):
    x = _vec(x)
    X = dft(x)
    return float(np.sum(np.abs(X)**2)/len(x)) if len(x) else 0.0


def rms(x):
    x = _vec(x)
    return float(np.sqrt(np.mean(x*x))) if len(x) else 0.0
