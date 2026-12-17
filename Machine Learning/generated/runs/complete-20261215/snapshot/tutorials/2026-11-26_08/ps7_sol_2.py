import numpy as np


# Activation helper
def activation(x, type):
    if type == "sigmoid":
        return 1 / (1 + np.exp(-x))
    elif type == "ReLU":
        return np.maximum(0, x)
    elif type == "tanh":
        return np.tanh(x)
    else:
        raise ValueError("Unknown activation type.")


# Feedforward network
def feedforward(nl, nh, act, layer, weights, biases, x):
    """
    Feedforward evaluation of a multi-layer neural network.
    
    Parameters
    ----------
    nl : int
        Number of layers.
    nh : list or array of ints
        Number of neurons in each layer.
    act : list of strings
        Activation function names for each layer.
    layer : list of strings
        Type of each layer ("FC" for fully connected).
    weights : list of numpy arrays
        weights[l] is the weight matrix for layer l, shape (nh[l], nh[l-1]).
    biases : list of numpy arrays
        biases[l] is the bias vector for layer l, shape (nh[l],).
    x : numpy array
        Input vector (dimension nh[0]).
    """

    a = x   # activation of the current layer

    for l in range(nl):
        if layer[l] == "FC":
            z = weights[l] @ a + biases[l]      # linear transformation
            a = activation(z, act[l])           # apply activation
        else:
            raise ValueError(f"Unknown layer type: {layer[l]}")
    
    return a


nl = 2
nh = [3, 2]                     # 3 neurons in L1, 2 in L2
act = ["ReLU", "sigmoid"]
layer = ["FC", "FC"]

weights = [
    np.random.randn(3, 2),      # layer 1: 3x2 matrix
    np.random.randn(2, 3)       # layer 2: 2x3 matrix
]

biases = [
    np.random.randn(3),
    np.random.randn(2)
]

x = np.array([1.0, -1.0])       # input vector of length 2

output = feedforward(nl, nh, act, layer, weights, biases, x)
print(output)

import pandas as pd


def load_layers(nl):
    weights = []
    biases = []

    for l in range(1, nl + 1):
        filename = f"layer{l}.csv"
        df = pd.read_csv(filename)

        # Last column is bias, others are weights
        W = df.iloc[:, :-1].to_numpy()
        b = df.iloc[:, -1].to_numpy()

        weights.append(W)
        biases.append(b)

    return weights, biases


# --- Network specification ---
nl = 5
nh = [5, 4, 3, 5, 1]
act = ["ReLU", "sigmoid", "ReLU", "sigmoid", "ReLU"]
layer = ["FC"] * 5

weights, biases = load_layers(nl)

x = np.array([0.1, -0.2, 0.3, -0.4, 0.5])

y_pred = feedforward(nl, nh, act, layer, weights, biases, x)
print("Predicted value:", y_pred)


def numeric_gradient_W1(feedforward, weights, biases, x, y, h=1e-4):
    W1 = weights[0]
    grad = np.zeros_like(W1)

    for i in range(W1.shape[0]):
        for j in range(W1.shape[1]):
            
            # Save original weight
            original = W1[i,j]
            
            # Evaluate L(W1 + h)
            W1[i,j] = original + h
            y_pred_plus = feedforward(5, nh, act, layer, weights, biases, x)
            L_plus = 0.5 * (y_pred_plus - y)**2
            
            # Evaluate L(W1 - h)
            W1[i,j] = original - h
            y_pred_minus = feedforward(5, nh, act, layer, weights, biases, x)
            L_minus = 0.5 * (y_pred_minus - y)**2
            
            # Central difference
            grad[i,j] = (L_plus - L_minus) / (2*h)
            
            # Restore original weight
            W1[i,j] = original

    return grad


grad_W1 = numeric_gradient_W1(feedforward, weights, biases, x, y=4)
print(grad_W1)


def activation_derivative(x, type):
    if type == "sigmoid":
        s = 1 / (1 + np.exp(-x))
        return s * (1 - s)
    elif type == "ReLU":
        return (x > 0).astype(float)
    elif type == "tanh":
        return 1 - np.tanh(x)**2
    else:
        raise ValueError("Unknown activation type.")
    

def backpropagation(nl, nh, act, layer, weights, biases, x, y):
    # ---- FORWARD PASS (store z and a for each layer) ----
    a = [None] * (nl + 1)
    z = [None] * nl

    a[0] = x

    for l in range(nl):
        z[l] = weights[l] @ a[l] + biases[l]
        a[l+1] = activation(z[l], act[l])

    # Loss = 0.5 * (a[L] - y)^2
    # dL/da = a[L] - y
    dL_da = a[-1] - y

    # ---- BACKWARD PASS ----
    grad_W = [None] * nl
    grad_b = [None] * nl

    # Start with output layer
    delta = dL_da * activation_derivative(z[-1], act[-1])

    for l in reversed(range(nl)):
        grad_W[l] = np.outer(delta, a[l])   # (nh[l] x nh[l-1])
        grad_b[l] = delta                   # (nh[l])

        if l > 0:
            # Propagate delta backward
            delta = (weights[l].T @ delta) * activation_derivative(z[l-1], act[l-1])

    return grad_W, grad_b


grad_W, grad_b = backpropagation(
    nl=5,
    nh=[5, 4, 3, 5, 1],
    act=["ReLU", "sigmoid", "ReLU", "sigmoid", "ReLU"],
    layer=["FC"] * 5,
    weights=weights,
    biases=biases,
    x=x,
    y=4
)

grad_W1 = grad_W[0]     # This is ∂L/∂W¹, a 5×5 matrix
print("Backprop gradient W1:")
print(grad_W1)