# 1. 开发者运行

```bash
# install uv
# 1. install
curl -LsSf https://astral.sh/uv/install.sh | sh
# 2. active uv
source $HOME/.local/bin/env # sh, bash, zsh
source $HOME/.local/bin/env.fish # fish

# start
chmod +x start.sh scripts/*.sh
./scripts/dev.sh
```

# 2. 使用者运行

```bash
# linux
chmod +x start.sh scripts/*.sh
./start.sh

# windows
./start.bat

uv remove livereload
```
