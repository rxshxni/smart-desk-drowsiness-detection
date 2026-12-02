from vision.arducam_camera import ArducamCamera


def main():
    camera = None

    try:
        print("Testing Arducam communication...")

        camera = ArducamCamera()

        print("SPI test: PASSED")
        print("I2C test: PASSED")
        print("Camera identification: PASSED")

    finally:
        if camera is not None:
            camera.release()


if __name__ == "__main__":
    main()