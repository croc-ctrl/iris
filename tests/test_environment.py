import torch


def test_tensor_operations():
    x = torch.ones(3, 4)
    assert x.sum().item() == 12
