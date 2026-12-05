# Lab 1 - Socket Echo Server & Latency Meter

- **Name:** Kentiter Ruby Atoator-Addingi
- **Matric number:** U23CP1003
- **N:** 1003

## Personalised parameters

| Parameter | Formula | Value |
|---|---|---|
| R (UDP rounds) | 5 + (N mod 16) | 16 |
| S_i (payload sizes) | 2^i, i = 6 .. 6 + (N mod 6) | 64 B, 128 B |
| C (max concurrent connections) | 2 + (N mod 7) | 4 |

## How to run

Python 3.11+ is required. From the project folder, with the virtual environment active:

```
# TCP
python server.py                 # terminal 1 (threaded, cap C = 4)
python client.py                 # terminal 2 (10 rounds)

# UDP (Exercise 1.1)
python server_udp.py             # terminal 1
python client_udp.py             # terminal 2 (R = 16 rounds)

# Payload sweep (Exercise 1.2) - needs the TCP server running
python sweep.py                  # required sizes [64, 128]
python sweep.py --extra          # also 1 KiB, 16 KiB, 256 KiB

# Concurrency cap (Exercise 1.3) - needs the TCP server running
python stress_clients.py --count 6 --hold 8
```

Options: `--host`, `--port`, `--rounds` (and `--max-conn` on the TCP server).
Stop any server with Ctrl+C.

## Measured RTT on my machine (TCP, 10 rounds, localhost)

```
rounds=10
min=0.065ms
mean=0.287ms
max=2.117ms
```

**Why is the mean not zero?** < even on localhost every message still passes through the operating system's network stack and socket system calls, and the program has to be scheduled to run again, so a round trip always takes some time.>

## UDP RTT (R = 16)

```
lost=0
min=0.091 ms
mean= 0.206 ms
max= 1.363 ms
```

## Payload sweep (sizes = [64, 128], plus extra)

```
size (B)   mins ms   mean ms   max ms
64         0.224     0.298     0.966
128        0.212     0.281     0.394   
1024       0.224     4.275     33.851
16384      0.311     0.375     0.469
262144     1.335     4.895     25.518
```

**Where does bandwidth start to dominate?** < RTT is roughly flat (about 0.2 to 0.3 ms minimum) from 64 B up to 16 KiB, so for small payloads the time is dominated by latency, the fixed cost of the socket calls and the OS network stack. At 256 KiB the minimum RTT rises to 1.335 ms, so bandwidth starts to dominate between 16 KiB and 256 KiB, where the time to transfer the data becomes longer than the fixed latency. The high mean and max at 1 KiB (4.275 ms and 33.851 ms) are caused by occasional spikes from other activity on my computer, since its minimum (0.224 ms) is the same as the smaller sizes.>

## Concurrency cap (C = 4)

```
active=1
Connection from ('127.0.0.1', 62191)
active=2
Connection from ('127.0.0.1', 62192)
active=3
Connection from ('127.0.0.1', 62193)
active=4
Connection from ('127.0.0.1', 62194)
active=4
rejected: cap reached (4)
active=4
rejected: cap reached (4)
closed ('127.0.0.1', 62191) active=3
closed ('127.0.0.1', 62192) active=2
closed ('127.0.0.1', 62193) active=1
closed ('127.0.0.1', 62194) active=0
```
