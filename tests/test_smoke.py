import numpy as np
import torch
from semicon_restore import SemiconRestoreNet
from semicon_restore.io import load_image, save_image


def test_shape_and_range():
    y=SemiconRestoreNet(channels=8,blocks=1)(torch.randn(2,1,16,16))
    assert y.shape==(2,1,32,32)
    assert 0 <= y.min() and y.max() <= 1


def test_npy_roundtrip(tmp_path):
    p=tmp_path/'x.npy'; np.save(p,np.random.randn(8,8).astype('float32'))
    x=load_image(p); save_image(x.clamp(0,1),tmp_path/'y.npy','.npy')
    assert np.load(tmp_path/'y.npy').shape==(8,8)

