# 🚦 Smart Traffic Control System

## Distributed Traffic Signal Coordination with Emergency Vehicle Priority

<div align="center">

![Python](https://img.shields.io/badge/Python-3.11-blue)
![Distributed Systems](https://img.shields.io/badge/Distributed-Systems-green)
![Pygame](https://img.shields.io/badge/Pygame-Simulation-orange)
![Algorithms](https://img.shields.io/badge/Algorithms-Traffic%20Optimization-red)
![License](https://img.shields.io/badge/License-MIT-yellow)

**An intelligent distributed traffic management platform that utilizes message passing, decentralized decision-making, dynamic signal coordination, and emergency vehicle prioritization to optimize urban traffic flow and reduce response times.**

</div>

---

# 📖 Overview

Smart Traffic Control System is a distributed traffic management solution designed to address congestion, inefficient signal timing, and delayed emergency response in modern urban environments.

Unlike traditional centralized traffic control systems, each traffic signal operates as an independent node capable of making local decisions based on real-time traffic conditions while communicating with neighboring intersections using message passing.

The system dynamically adjusts traffic signal states based on:

* Vehicle queue length
* Traffic density
* Vehicle speed
* Emergency vehicle presence
* Neighboring intersection status

This architecture improves scalability, fault tolerance, responsiveness, and emergency vehicle movement.

---

# 🎯 Key Features

## 🚦 Distributed Traffic Signal Control

* Independent traffic signal nodes
* Decentralized decision making
* Local traffic analysis
* Adaptive signal timing
* Dynamic congestion management

## 📡 Message Passing Architecture

* Inter-signal communication
* Real-time state synchronization
* Distributed coordination
* Neighbor awareness
* Low-latency traffic updates

## 🚑 Emergency Vehicle Priority

Supports multiple emergency vehicle categories:

| Vehicle Type   | Priority |
| -------------- | -------- |
| Ambulance      | Highest  |
| Fire Truck     | High     |
| Police Vehicle | Medium   |

Features:

* Automatic emergency detection
* Signal override mechanism
* Green corridor generation
* Coordinated intersection clearing
* Reduced emergency response time

---

## ⚡ Dynamic Signal Optimization

The system continuously evaluates:

* Queue lengths
* Vehicle speeds
* Traffic density
* Emergency status

and dynamically allocates green signals to maximize throughput while minimizing waiting time.

---

## 🔒 Safety Mechanisms

* Collision-free movement
* Minimum safe distance enforcement
* Lane discipline management
* Deadlock prevention
* Traffic synchronization

---

# 🏗 System Architecture

```text
                    ┌─────────────────────┐
                    │ Traffic Network     │
                    └─────────┬───────────┘
                              │
                              ▼
        ┌───────────────────────────────────────┐
        │ Distributed Signal Nodes              │
        └───────────────────────────────────────┘
            │           │            │
            ▼           ▼            ▼

     Signal A      Signal B      Signal C
        │             │             │
        └──── Message Passing ──────┘
                      │
                      ▼

        ┌────────────────────────────┐
        │ Decision Engine            │
        │ Queue Analysis             │
        │ Speed Analysis             │
        │ Emergency Detection        │
        └─────────────┬──────────────┘
                      │
                      ▼

        ┌────────────────────────────┐
        │ Signal Coordination        │
        │ Green Corridor Creation    │
        │ Priority Scheduling        │
        └────────────────────────────┘
```

---

# ⚙ Technology Stack

## Core Technologies

* Python
* Pygame
* Distributed Systems Concepts
* Message Passing
* Scheduling Algorithms

## Algorithms & Concepts

* Priority Scheduling
* Queue Management
* Dynamic Resource Allocation
* Synchronization
* Deadlock Avoidance
* Distributed Decision Making

---

# 🧠 Core Distributed System Concepts

## Decentralization

Each traffic signal functions independently without a centralized controller.

## Message Passing

Traffic nodes exchange:

* Queue length
* Vehicle speed
* Emergency status
* Signal state

## Synchronization

Signals coordinate state transitions to avoid conflicting traffic movements.

## Fault Tolerance

Failure of one node does not impact the entire network.

---

# 🚑 Emergency Vehicle Management

The system provides intelligent emergency handling through:

### Priority-Based Scheduling

```text
Ambulance > Fire Truck > Police
```

### Green Corridor Generation

* Automatic route clearing
* Neighbor coordination
* Signal synchronization
* Continuous vehicle movement

### Real-Time Override

Signals dynamically adjust to provide immediate passage for emergency vehicles.

---

# 📊 Performance Metrics

The system evaluates:

## Average Waiting Time

Measures reduction in vehicle delays.

## Throughput

Number of vehicles processed per unit time.

## Queue Length Distribution

Evaluates traffic balancing across intersections.

## Emergency Response Time

Measures travel efficiency for emergency vehicles.

## Fairness Index

Ensures no traffic lane experiences starvation.

## Communication Overhead

Measures message-passing efficiency between nodes.

---

# 📈 Simulation Results

The distributed traffic management approach demonstrates:

* Reduced average waiting time
* Improved vehicle throughput
* Better load balancing
* Faster emergency response
* Fair traffic allocation
* Efficient signal coordination

Compared to conventional fixed-time systems, the distributed architecture significantly improves traffic efficiency and emergency vehicle movement.

---

# 📁 Project Structure

```text
Smart-Traffic-Control-System
│
├── src/
│   ├── traffic_nodes/
│   ├── signal_controller/
│   ├── emergency_handler/
│   ├── communication/
│   └── simulation/
│
├── assets/
│
├── reports/
│
├── screenshots/
│
├── requirements.txt
│
└── README.md
```

---

# 🚀 Getting Started

## Clone Repository

```bash
git clone https://github.com/manognabulle/Smart-Traffic-Control-Distributed-Systems.git
```

## Navigate

```bash
cd Smart-Traffic-Control-Distributed-Systems
```

## Install Dependencies

```bash
pip install -r requirements.txt
```

## Run Simulation

```bash
python main.py
```

---

# 🔬 Future Enhancements

* Machine Learning Traffic Prediction
* Reinforcement Learning Signal Optimization
* IoT Sensor Integration
* Vehicle-to-Infrastructure Communication
* Smart City Integration
* Real-Time GPS Emergency Tracking
* Multi-City Traffic Coordination
* Cloud-Based Monitoring Dashboard

---

# 💼 Engineering Highlights

* Developed a distributed traffic control framework using message passing.
* Implemented dynamic signal allocation based on real-time traffic conditions.
* Designed emergency vehicle prioritization and green corridor creation mechanisms.
* Applied operating system concepts including scheduling and synchronization.
* Built a scalable and fault-tolerant decentralized architecture.
* Simulated large-scale traffic environments using Python and Pygame.

---

# 👩‍💻 Author

**Manogna Bulle**

B.Tech Computer Science Engineering
Amrita Vishwa Vidyapeetham

GitHub: https://github.com/manognabulle

---

## ⭐ If you find this project useful, consider starring the repository.
