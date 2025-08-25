import numpy as np
import os
import datetime
import pandas as pd
import torch
from .utils import read_logfile, write_to_logfile


class SilicoPumpController:
    def __init__(self, noise_std):
        """
        Initializes a SilicoPumpController object.

        Parameters:
        - noise_std (float): Standard deviation of noise to be added during color mixing.

        Returns:
        - None

        Notes:
        - Initializes attributes for noise standard deviation, target mixture, and target color.
        - Creates a "silicologs" folder if it doesn't exist and a log file with the current date and time.
        """

        self.noise_std = noise_std

        self.target_mixture = [0.25, 0.25, 0.25, 0.25]
        self.target_color = [255, 255, 255]
        self.true_coefficients = np.array(
            [[255, 0, 0], [0, 255, 0], [0, 0, 255], [255, 255, 0]]
        )
        self.ph_coefficient = np.array([[7.0], [7.0], [7.0], [7.0]])

        # Create "logs" folder if it doesn't exist
        if not os.path.exists("silicologs"):
            os.makedirs("silicologs")

        # Create a log file with the current date and time and write column names
        now = datetime.datetime.now()
        self.log_file = f"silicologs/silicolog_{now.strftime('%d%m%Y_%H%M%S')}.csv"
        log_df = pd.DataFrame(
            columns=["mixture", "measurement", "target_mixture", "target_measurement"]
        )
        log_df.to_csv(self.log_file, index=False)

    def set_color_coefficient(
        self, r=[255, 0, 0], g=[0, 255, 0], b=[0, 0, 255], y=[255, 255, 0]
    ) -> None:
        """
        Sets the color coefficients for the pump controller.

        Parameters:
        - r, g, b, y (list): Lists of length 3 representing RGB values for red, green, blue, and yellow.

        Returns:
        - None

        Notes:
        - Validates that each list is of length 3, contains positive numbers that do not exceed 255.
        - Updates the true_coefficients attribute.
        """
        for color in [r, g, b, y]:
            if len(color) != 3 or any(c < 0 or c > 255 for c in color):
                raise ValueError(
                    "Each color coefficient must be a list of 3 numbers between 0 and 255."
                )

        self.true_coefficients = np.array([r, g, b, y])

    def set_ph_coefficient(self, r=7.0, g=10.0, b=4.0, y=3.0) -> None:
        """
        Sets the pH coefficients for the pump controller.

        Parameters:
        - r, g, b, y (float or int): pH values for red, green, blue, and yellow.

        Returns:
        - None

        Notes:
        - Validates that each value is between 0 and 14.
        - Converts integer values to float.
        """
        for value in [r, g, b, y]:
            if not (0 <= value <= 14):
                raise ValueError("Each pH coefficient must be between 0 and 14.")

        # Convert integers to floats
        r, g, b, y = map(float, [r, g, b, y])

        self.ph_coefficient = np.array([[r], [g], [b], [y]])

    def mix_color(self, col_list, changing_target=False, ph=False):
        """
        Mixes colors based on the provided color coefficients and adds noise.

        Parameters:
        - col_list (list or numpy.ndarray): List of color coefficients for mixing.
        - changing_target (bool, optional): If True, the mixing is considered as changing the target.
        - ph (bool, optional): If True, pH value of the solution will also be returned.

        Returns:
        - numpy.ndarray: The mixed color with added noise.

        Notes:
        - Uses true color coefficients to mix colors and adds noise with the specified standard deviation.
        - Appends color mixture and measurement data to the log file unless changing_target is True.
        """

        # Normalization
        col_list = np.array(col_list).reshape(
            4,
        )  # Make sure that input list has np shape (4,)
        col_list[col_list < 0] = 0
        if col_list.sum() == 0:
            col_list = [0.25, 0.25, 0.25, 0.25]
        else:
            col_list = np.divide(col_list, col_list.sum())

        mixed_color = np.dot(col_list, self.true_coefficients)
        noise = np.random.normal(0, self.noise_std, mixed_color.shape)
        mixed_color_with_noise = np.clip(mixed_color + noise, 0, 255)

        if not changing_target:
            # Append color mixture and measurement data to the log file
            write_to_logfile(
                np.round(col_list, 2),
                np.round(mixed_color_with_noise,2),
                self.target_mixture,
                self.target_color,
                self.log_file,
            )

        if ph:
            # Noise must be scalar and have much lower magnitude.
            ph_with_noise = np.dot(col_list, self.ph_coefficient)[0] + (noise[0] / 20.0)
            return mixed_color_with_noise, ph_with_noise

        return mixed_color_with_noise

    def change_target(self, target_mixture):
        """
        Changes the target mixture and computes the corresponding target color.

        Parameters:
        - target_mixture (list or numpy.ndarray): New target color mixture.

        Returns:
        - numpy.ndarray: The new target color.

        Notes:
        - Updates target_mixture and target_color attributes.
        - Prints information about the change.
        """

        self.target_mixture = target_mixture
        self.target_color = self.mix_color(target_mixture, changing_target=True)

        print(
            f"Silico target changed to {self.target_color}. Created by {self.target_mixture}."
        )

        return self.target_color
