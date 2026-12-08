import sys, unittest
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "code"))
import sps_core as s

class TestSPS(unittest.TestCase):
    def test_add(self): np.testing.assert_allclose(s.add([1,2,3],[3,1,-1]),[4,3,2])
    def test_subtract(self): np.testing.assert_allclose(s.subtract([1,2,3],[3,1,-1]),[-2,1,4])
    def test_multiply(self): np.testing.assert_allclose(s.multiply([1,2,3],[3,1,-1]),[3,2,-3])
    def test_length_guard(self):
        with self.assertRaises(ValueError): s.add([1,2],[1])
    def test_finite_guard(self):
        with self.assertRaises(ValueError): s.add([1,np.nan],[1,2])
    def test_convolution_manual(self): np.testing.assert_allclose(s.convolve_full([1,2,3],[1,-1,2]),[1,1,3,1,6])
    def test_impulse_identity(self): np.testing.assert_allclose(s.convolve_full([2,-1,4],[1]),[2,-1,4])
    def test_convolution_commutative(self): np.testing.assert_allclose(s.convolve_full([1,2],[3,4,5]),s.convolve_full([3,4,5],[1,2]))
    def test_fir_causal(self): np.testing.assert_allclose(s.fir_causal([1,2,3],[.5,.5]),[.5,1.5,2.5])
    def test_dft_idft_roundtrip(self): np.testing.assert_allclose(s.idft(s.dft([1,0,-1,0])).real,[1,0,-1,0],atol=1e-12)
    def test_parseval(self): self.assertAlmostEqual(s.parseval_time_energy([1,2,3]),s.parseval_frequency_energy([1,2,3]),places=11)
    def test_empty_convolution(self): self.assertEqual(len(s.convolve_full([], [1,2])),0)

if __name__ == '__main__': unittest.main(verbosity=2)
