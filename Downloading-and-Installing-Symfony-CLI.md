## Step 1: Install Symfony CLI
The Symfony CLI is a developer tool that helps you build, run, and manage Symfony applications directly from your terminal. It is open-source, available for macOS, Windows, and Linux, and requires a one-time installation. Learn more about [Symfony CLI](https://symfony.com/download).

---

## **Linux Installation**

### **Method 1: Installer (via wget or curl)**
```sh
wget https://get.symfony.com/cli/installer -O - | bash
curl -sS https://get.symfony.com/cli/installer | bash
```

### **Method 2: Homebrew**
```sh
brew install symfony-cli/tap/symfony-cli
```

### **Method 3: Debian/Ubuntu (APT-based Linux)**
```sh
curl -1sLf 'https://dl.cloudsmith.io/public/symfony/stable/setup.deb.sh' | sudo -E bash
sudo apt install symfony-cli
```

### **Method 4: Fedora/CentOS/SUSE/RedHat (YUM-based Linux)**
Use `yum` instead of `dnf` on older versions.
```sh
curl -1sLf 'https://dl.cloudsmith.io/public/symfony/stable/setup.rpm.sh' | sudo -E bash
sudo dnf install symfony-cli
```

### **Method 5: Alpine Linux (APK-based Linux)**
```sh
sudo apk add --no-cache bash
curl -1sLf 'https://dl.cloudsmith.io/public/symfony/stable/setup.alpine.sh' | sudo -E bash
sudo apk add symfony-cli
```

### **Method 6: Binaries**
[Download standalone binaries](https://github.com/symfony/cli) for `386`, `amd64`, `arm64`, and `armv6`.

### **Cloudsmith Packages**
Package repository hosting is provided by [Cloudsmith](https://cloudsmith.io/), a universal package management solution that allows you to create, store, and share packages securely.

---

## **macOS Installation**

### **Method 1: Installer (via wget or curl)**
```sh
wget https://get.symfony.com/cli/installer -O - | bash
curl -sS https://get.symfony.com/cli/installer | bash
```

### **Method 2: Homebrew**
```sh
brew install symfony-cli/tap/symfony-cli
```

---

## **Windows Installation**
> [!NOTE]  
> If you haven't downloaded **Scoop** yet, run this in your PowerShell:
```shell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
Invoke-RestMethod -Uri https://get.scoop.sh | Invoke-Expression
```
### **Method 1: Scoop**
```sh
scoop install symfony-cli
```

### **Method 2: Chocolatey**
```sh
choco install symfony-cli
```

Once installed, verify the installation by running:
```sh
symfony version
```

