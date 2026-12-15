
# 🤖 Automated Robotic Finger Using EMG Signals

## 📌 Overview
This project focuses on developing an automated robotic finger controlled using EMG (Electromyography) signals.

The system captures muscle activity through OpenBCI hardware, processes the signals using Python, and sends commands to a microcontroller to control robotic finger movement.

The main objective is to develop a BCI-based assistive robotic system that can help individuals with limited finger mobility.

## 🎯 Objectives
- Acquire EMG signals using OpenBCI.
- Process real-time biosignals using Python.
- Detect muscle activity using RMS calculation.
- Generate OPEN and CLOSE commands.
- Control robotic finger movement using ESP32.
- Develop an affordable assistive robotic system.

## ⚙️ Technologies Used
- Python
- OpenBCI Cyton / Ganglion
- BrainFlow
- NumPy
- PySerial
- ESP32
- EMG Sensors
- Servo Motors

## 🧠 Working Principle

1. EMG sensors capture muscle activity.
2. OpenBCI acquires the biological signals.
3. Python processes the incoming signals.
4. RMS calculation identifies muscle activity.
5. A predefined threshold determines the finger movement.
6. Commands are transmitted through serial communication.
7. ESP32 controls the robotic finger mechanism.

## 🔄 System Workflow

```text
Muscle Activity
      |
      v
   EMG Sensor
      |
      v
 OpenBCI Board
      |
      v
 Signal Acquisition
      |
      v
 Python Processing
      |
      v
  RMS Calculation
      |
      v
Threshold Detection
      |
   +--+--+
   |     |
  OPEN  CLOSE
   |     |
   +--+--+
      |
      v
Serial Communication
      |
      v
     ESP32
      |
      v
 Robotic Finger
```

## 📂 Repository Structure

```text
Automated-Robot-finger-/
│
├── README.md
├── emg_controller2.py
└── emg_fingercontroller.py
```

## 🛠️ Hardware Requirements

- OpenBCI Ganglion / Cyton
- EMG Electrodes
- ESP32 Microcontroller
- Robotic Finger Mechanism
- Servo Motor or compatible actuator
- Connecting Wires
- Power Supply
- Computer or Laptop

## 💻 Software Requirements

- Python 3.x
- NumPy
- BrainFlow
- PySerial

## 🚀 Installation

### 1. Clone the Repository

```bash
git clone https://github.com/SakshamBansal753/Automated-Robot-finger-.git
```

### 2. Open Project Directory

```bash
cd Automated-Robot-finger-
```

### 3. Install Dependencies

```bash
pip install numpy brainflow pyserial
```

### 4. Configure Hardware

Configure your OpenBCI device, EMG channel, threshold, ESP32 serial port, and baud rate in the Python scripts.

### 5. Run the Program

```bash
python emg_controller2.py
```

Or:

```bash
python emg_fingercontroller.py
```

## 📊 RMS Signal Processing

The system uses Root Mean Square (RMS) to calculate muscle activity.

Formula:

\[
RMS = \sqrt{\frac{1}{N}\sum_{i=1}^{N}x_i^2}
\]

Where:
- N = Number of samples
- x = EMG signal samples
- RMS = Signal intensity

The RMS value is compared with a predefined threshold to generate finger movement commands.

## ✨ Features

- Real-time EMG signal acquisition.
- Muscle activity detection.
- RMS-based signal processing.
- Automatic finger OPEN/CLOSE control.
- OpenBCI connectivity.
- ESP32-based robotic control.
- Configurable threshold values.

## 🔮 Future Scope

- Multi-finger robotic hand development.
- Machine learning-based signal classification.
- Improved EMG noise filtering.
- Adaptive threshold detection.
- Wireless robotic hand control.
- Advanced assistive robotics applications.

## ⚠️ Limitations

- EMG signals vary between users.
- Electrode placement affects signal quality.
- Threshold calibration is required.
- Hardware connection and power supply must be configured correctly.

## 👨‍💻 Author

**Saksham Bansal**

GitHub: https://github.com/SakshamBansal753

## 📜 License

No license has currently been specified.

---

⭐ If you like this project, please give it a star!
