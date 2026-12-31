---
title: "Enviroment"
aliases:
  - Enviroment
domain: systems-and-os
topic: hardware-and-embedded
status: seed
tags:
  - systems-and-os/hardware-and-embedded
created: 2025-11-27
updated: 2025-11-27
---

```bash
sudo apt update && sudo apt install -y git python3 python3-pip cmake build-essential libusb-1.0-0-dev
```

- **Linux & macOS**: `python3 -m pip install --upgrade ufbt`
- **Windows**: `py -m pip install --upgrade ufbt`

```bash
git clone https://github.com/flipperdevices/flipperzero-firmware.git
cd flipperzero-firmware && ./fbt
```

![image-20251113221358097](https://cdn.jsdelivr.net/gh/hesphoros/blogimages@main/img/image-20251113221358097.png)

参见: [flipperdevices/flipperzero-firmware: Flipper Zero firmware source code](https://github.com/flipperdevices/flipperzero-firmware)
