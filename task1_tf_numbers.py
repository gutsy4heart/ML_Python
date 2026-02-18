import numpy as np
import tensorflow as tf
import matplotlib.pyplot as plt

def main():
    x = np.arange(-50, 51, dtype=np.float32).reshape(-1,1)
    y = (2 * x + 1).astype(np.float32)

    model = tf.keras.Sequential([
        tf.keras.layers.Dense(1, input_shape=(1,))
    ])
    model.compile(optimizer="adam", loss="mse")
    history = model.fit(x,y,epochs=200, verbose=0)
    final_loss = history.history["loss"][-1]
    print(f"Final loss (MSE): {final_loss}")

    test_x = np.array([[-10], [0], [10], [23]], dtype=np.float32)
    pred = model.predict(test_x, verbose=0)

    print("\n x |  pred |   true")
    for xi, pi in zip(test_x, pred):
        true_y = 2 * xi[0] + 1
        print(f"{xi[0]:>3.0f} | {pi[0]:> 7.2f}  |  {true_y:>7.2f}")

    plt.plot(history.history["loss"])
    plt.title("Training Loss (MSE)")
    plt.xlabel("Epoch")
    plt.ylabel("Loss")
    plt.show()

if __name__ == "__main__":
    main()


