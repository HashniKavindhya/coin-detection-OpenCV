"""Compatibility entry point for the coin detector."""

from src.coin_detect import (  # noqa: F401
    SAMPLE, annotate, contour_circles, detect_coins, main, read_image,
)

if __name__ == "__main__":
    main()
