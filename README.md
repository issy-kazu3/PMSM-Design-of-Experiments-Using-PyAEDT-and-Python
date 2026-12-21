# PMSM-Design-of-Experiments-Using-PyAEDT-and-Python
IPMSM DOE work flow using Ansys Pyaedt and python.

# 1. Overview

This project demonstrates a Python-based Design of Experiments (DOE) workflow for an Interior Permanent Magnet Synchronous Motor (IPMSM) using Ansys Maxwell 2D and PyAEDT.

The project started as an exercise to explore the capabilities of PyAEDT.

An existing Ansys motor simulation example was first modified to support parametric geometry and operating conditions. A Python-based DOE framework was then developed and integrated with the simulation workflow.

The objective is to demonstrate how electromagnetic simulation, design parameter exploration, and automated result extraction can be combined into a practical engineering workflow.

![Parameters](image/overview.png)



# 2. Development Approach

The workflow was developed in three stages.

## Step 1: Parametric Motor Model

An Ansys PyAEDT motor example was used as the starting point.

The original model was modified to allow external control of motor geometry and operating conditions through Python.

The main parameters include:

- Permanent magnet V-angle
- Magnet depth, length, and thickness
- Current phase angle
- Rotor and stator dimensions
- Winding parameters
- Operating speed and current


<img src="image/parameters.png" width="400">

## Step 2: Python-Based DOE Framework

A DOE framework was added to automate multiple simulation cases.

The main features include:

- Python GUI for defining DOE conditions
- Parameter ranges and increments
- Selectable output parameters
- Simulation progress monitoring
- Elapsed, average, and estimated remaining time
- CSV-based input configuration

The GUI is designed to provide flexibility while keeping the simulation workflow relatively simple.

![Parameters](image/gui.png)

## Step 3: Automated Result Extraction

Simulation results are automatically collected and exported to CSV files.

The outputs include:

**Motor performance**

- Average torque
- Torque ripple
- Efficiency

**Losses**

- Stator core loss
- Rotor core loss
- Magnet loss
- Copper loss

**Electrical characteristics**

- Back EMF
- d-axis and q-axis currents

**Magnetic characteristics**

- Stator flux density
- Minimum magnetic field strength in permanent magnets

The output items can be selected according to the purpose of the analysis.



<img src="image/reult.png" width="600">

# 3. Computational Cost and Flexibility

One consideration in this project was the balance between computational cost and the amount of extracted information.

Detailed magnetic field evaluations can significantly increase the simulation time.

For the current model, typical computation times are approximately:

- **2–2.5 minutes per case: Standard performance and loss calculations**
- **4–5 minutes per case: Including additional magnetic field evaluations**

These values are specific to the current simulation environment and settings.

Users can select the required output parameters to balance computational cost and analysis detail.

Core loss results may also be affected by mesh resolution. Mesh sensitivity should therefore be considered when interpreting the results.

# 4. Input Configuration and Customization

The simulation conditions are defined using an external CSV file.

This approach allows parameters that are not exposed in the GUI to be modified without redesigning the interface.

The simulation parameters are managed through the Python dictionary dic_cond.

GUI Customization

The current GUI reflects my personal interests and design priorities.

It is not intended to be a universal interface.

Users are encouraged to modify or extend the GUI according to their own applications.

The dic_cond dictionary provides a common interface for managing simulation parameters.

# 5. Output Files

The workflow generates CSV files containing:

  　　　1.**Initial conditions:** Motor geometry and operating parameters

  　　　2.**DOE conditions:** Parameter combinations used in the simulations

  　　　3.**Simulation results:** Calculated motor characteristics for each DOE case

These files can be used for further analysis, visualization, or optimization using external tools.

# 6. Scope and Limitations

This project is intended as an example of simulation automation and design exploration using PyAEDT.

It is not a fully validated motor design tool.

The accuracy of the results depends on the electromagnetic model, material properties, mesh resolution, and numerical settings.

Users should verify the results according to their intended applications.

# 7. References and Acknowledgments

This project was developed by extending an example provided by Ansys.

The original PyAEDT motor simulation example served as the starting point for the development.

- Ansys PyAEDT: PM Synchronous Motor Transient Analysis
   https://github.com/ansys/pyaedt-examples/blob/main/examples/low_frequency/motor/aedt_motor/pm_synchronous.py

The parametric modifications, DOE framework, GUI, progress monitoring, and automated data extraction were developed as part of this project.
