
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

# BrainFlow channel index
EMG_CHANNEL = 1

# Number of EMG samples used for RMS
WINDOW_SIZE = 100


# ---------------- EMG threshold ----------------
THRESHOLD = 4500


# ---------------- Timing / stability ----------------

# How often the EMG is checked
POLL_INTERVAL = 0.05          # 50 ms

# Number of consecutive windows that must agree
# before changing state
REQUIRED_CONFIRMATIONS = 3

# Minimum time between commands sent to ESP32
COMMAND_COOLDOWN = 0.30      # 300 ms


# ---------------- ESP32 ----------------
ESP32_PORT = "COM17"
ESP32_BAUD = 115200


# ============================================================
# RMS FUNCTION
# ============================================================

def calculate_rms(signal):
    return np.sqrt(np.mean(np.square(signal)))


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

# ESP32 usually resets when serial connection opens
time.sleep(2)

# Clear any old data
esp32.reset_input_buffer()
esp32.reset_output_buffer()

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

    # --------------------------------------------------------
    # Prepare Ganglion
    # --------------------------------------------------------

    board.prepare_session()

    print("✓ Ganglion connected")

    board.start_stream()

    print("✓ Ganglion streaming")


    print("\n========================================")
    print("       SYSTEM READY")
    print("========================================")

    print(f"EMG Channel          : {EMG_CHANNEL}")
    print(f"Threshold            : {THRESHOLD}")
    print(f"Window Size          : {WINDOW_SIZE}")
    print(f"Poll Interval        : {POLL_INTERVAL * 1000:.0f} ms")
    print(f"Required Confirmations: {REQUIRED_CONFIRMATIONS}")
    print(f"Command Cooldown     : {COMMAND_COOLDOWN * 1000:.0f} ms")
    print(f"ESP32                : {ESP32_PORT}")

    print("\nPress CTRL+C to stop.\n")


    # --------------------------------------------------------
    # Give Ganglion time to fill buffer
    # --------------------------------------------------------

    time.sleep(1)


    # ========================================================
    # INITIAL STATE
    # ========================================================

    current_state = None

    # Candidate state waiting for confirmation
    candidate_state = None

    # How many times candidate state has appeared
    confirmation_count = 0

    # Time when last command was sent
    last_command_time = 0


    # ========================================================
    # REAL-TIME LOOP
    # ========================================================

    while True:

        loop_start = time.monotonic()


        # ----------------------------------------------------
        # Get latest EMG samples
        # ----------------------------------------------------

        data = board.get_current_board_data(WINDOW_SIZE)


        # Not enough samples yet
        if data.shape[1] < WINDOW_SIZE:

            time.sleep(POLL_INTERVAL)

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

            detected_state = "CLOSE"

        else:

            detected_state = "OPEN"


        # ====================================================
        # STATE DEBOUNCING
        # ====================================================

        if detected_state == candidate_state:

            # Same state detected again
            confirmation_count += 1

        else:

            # New candidate state
            candidate_state = detected_state

            confirmation_count = 1


        # ====================================================
        # CONFIRMED STATE
        # ====================================================

        if confirmation_count >= REQUIRED_CONFIRMATIONS:

            now = time.monotonic()

            cooldown_finished = (
                now - last_command_time
                >= COMMAND_COOLDOWN
            )


            # ------------------------------------------------
            # Only send if:
            #
            # 1. State changed
            # 2. Cooldown finished
            # ------------------------------------------------

            if (
                candidate_state != current_state
                and cooldown_finished
            ):

                command = candidate_state + "\n"

                esp32.write(
                    command.encode()
                )

                esp32.flush()

                current_state = candidate_state

                last_command_time = now

                print(
                    f"\n>>> COMMAND SENT: "
                    f"{candidate_state}"
                )

                # Reset confirmation counter
                confirmation_count = 0


        # ====================================================
        # LIVE DISPLAY
        # ====================================================

        state_display = (
            current_state
            if current_state is not None
            else "----"
        )

        print(
            f"\rRMS: {rms:8.2f} | "
            f"DETECTED: {detected_state:5s} | "
            f"STATE: {state_display:5s} | "
            f"CONF: {confirmation_count}/{REQUIRED_CONFIRMATIONS}",
            end="",
            flush=True
        )


        # ====================================================
        # CONTROL LOOP TIMING
        # ====================================================

        elapsed = time.monotonic() - loop_start

        sleep_time = POLL_INTERVAL - elapsed

        if sleep_time > 0:

            time.sleep(sleep_time)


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

    # --------------------------------------------------------
    # Stop Ganglion
    # --------------------------------------------------------

    try:

        board.stop_stream()

    except:

        pass


    try:

        board.release_session()

    except:

        pass


    # --------------------------------------------------------
    # Stop ESP32
    # --------------------------------------------------------

    try:

        esp32.write(b"STOP\n")

        esp32.flush()

        time.sleep(0.2)

        esp32.close()

    except:

        pass


    print("System stopped safely.")

