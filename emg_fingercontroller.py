import time
import numpy as np
import serial

from brainflow.board_shim import (
    BoardShim,
    BrainFlowInputParams,
    BoardIds
)


# ============================================================
# CONFIGURATION
# ============================================================

# ---------------- Ganglion ----------------

GANGLION_MAC = "f0:82:b3:40:a2:1e"

BOARD_ID = BoardIds.GANGLION_NATIVE_BOARD.value

EMG_CHANNEL =1

WINDOW_SIZE = 100


# ---------------- EMG threshold ----------------

THRESHOLD = 5500


# ---------------- ESP32 ----------------

ESP32_PORT = "COM17"

ESP32_BAUD = 115200


# ============================================================
# RMS FUNCTION
# ============================================================

def calculate_rms(signal):

    return np.sqrt(
        np.mean(
            np.square(signal)
        )
    )


# ============================================================
# CONNECT TO ESP32
# ============================================================

print("========================================")
print("       EMG FINGER CONTROLLER")
print("========================================")

print("\nConnecting to ESP32...")

esp32 = serial.Serial(
    ESP32_PORT,
    ESP32_BAUD,
    timeout=1
)

# Give ESP32 time to reset after serial connection
time.sleep(2)

print("✓ ESP32 connected")


# ============================================================
# CONNECT TO GANGLION
# ============================================================

print("\nConnecting to Ganglion...")

params = BrainFlowInputParams()

params.mac_address = GANGLION_MAC

board = BoardShim(
    BOARD_ID,
    params
)


try:

    board.prepare_session()

    print("✓ Ganglion connected")

    board.start_stream()

    print("✓ Ganglion streaming")

    print("\n========================================")
    print("       SYSTEM READY")
    print("========================================")

    print(f"EMG Channel : {EMG_CHANNEL}")
    print(f"Threshold   : {THRESHOLD}")
    print(f"ESP32       : {ESP32_PORT}")

    print("\nPress CTRL+C to stop.\n")


    # Give the Ganglion time to fill its buffer
    time.sleep(1)


    # ========================================================
    # INITIAL STATE
    # ========================================================

    current_state = None


    # ========================================================
    # REAL-TIME LOOP
    # ========================================================

    while True:

        # ----------------------------------------------------
        # Get latest EMG samples
        # ----------------------------------------------------

        data = board.get_current_board_data(
            WINDOW_SIZE
        )


        if data.shape[1] < WINDOW_SIZE:

            time.sleep(0.05)

            continue


        # ----------------------------------------------------
        # Extract EMG channel
        # ----------------------------------------------------

        signal = data[
            EMG_CHANNEL,
            -WINDOW_SIZE:
        ]


        # ----------------------------------------------------
        # Calculate RMS
        # ----------------------------------------------------

        rms = calculate_rms(signal)


        # ----------------------------------------------------
        # Threshold decision
        # ----------------------------------------------------

        if rms >= THRESHOLD:

            new_state = "CLOSE"

        else:

            new_state = "OPEN"


        # ----------------------------------------------------
        # Send command ONLY when state changes
        # ----------------------------------------------------

        if new_state != current_state:

            command = new_state + "\n"

            esp32.write(
                command.encode()
            )
 
            current_state = new_state

            print(
                f"\n>>> COMMAND SENT: {new_state}"
            )
            esp32.wait(200)


        # ----------------------------------------------------
        # Display live information
        # ----------------------------------------------------

        print(
            f"\rRMS: {rms:8.2f} | "
            f"STATE: {current_state:5s}",
            end="",
            flush=True
        )


        time.sleep(0.05)


# ============================================================
# STOP
# ============================================================

except KeyboardInterrupt:

    print("\n\nStopping system...")


except Exception as e:

    print("\n\nERROR:")
    print(e)


finally:

    print("\nStopping Ganglion...")

    try:
        board.stop_stream()
    except:
        pass

    try:
        board.release_session()
    except:
        pass


    # Send STOP to servo
    try:

        esp32.write(
            b"STOP\n"
        )

        time.sleep(0.2)

        esp32.close()

    except:
        pass


    print("System stopped safely.")