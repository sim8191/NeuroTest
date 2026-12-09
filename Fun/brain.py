import numpy as np


class Brain:

    def __init__(self):

        # 신경망 구조
        self.input_size = 5
        self.hidden_size = 8
        self.output_size = 2

        # 입력층 -> 은닉층 가중치
        self.weights1 = np.random.uniform(
            -1, 1,
            (self.input_size, self.hidden_size)
        )

        # 은닉층 편향
        self.bias1 = np.random.uniform(
            -1, 1,
            self.hidden_size
        )

        # 은닉층 -> 출력층 가중치
        self.weights2 = np.random.uniform(
            -1, 1,
            (self.hidden_size, self.output_size)
        )

        # 출력층 편향
        self.bias2 = np.random.uniform(
            -1, 1,
            self.output_size
        )

    # ==============================
    # 활성화 함수
    # ==============================

    def activation(self, x):

        return np.tanh(x)

    # ==============================
    # 순전파 (Forward Propagation)
    # ==============================

    def forward(self, inputs):

        inputs = np.array(inputs, dtype=float)

        # 입력층 -> 은닉층
        hidden = self.activation(
            np.dot(inputs, self.weights1)
            + self.bias1
        )

        # 은닉층 -> 출력층
        output = self.activation(
            np.dot(hidden, self.weights2)
            + self.bias2
        )

        # 회전 방향 (-1 ~ 1)
        rotation = float(output[0])

        # 이동 속도 (0 ~ 1)
        speed = float((output[1] + 1) / 2)

        return rotation, speed