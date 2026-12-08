![](https://cdn.jsdelivr.net/gh/hesphoros/blogimages@main/img/figure.png)

# About hesphoros.github.io

A website simulating linux system's GUI, using theme of Deepin distro.


### Packages

env
```
nvm install 16
nvm use 16.20.2
```

This website (source code here) uses these sources:

```

@vue/cli 4.5.11, Blank template with ESLint
vuetify default settings
node-sass & sass-loader
tailwindcss + postcss
animate.css
vuex
vue-router
axios & vue-axios
vue-wechat-title

```
Markdown render is powered by 
```
markdown-it-vue
```
Music player is basic on
```
vue-aplayer
```

This project is inspired by:

- [https://evankarageorgos.github.io/hue/grid.html](https://evankarageorgos.github.io/hue/grid.html)
- [https://github.com/puruvj/macos-web](https://github.com/puruvj/macos-web)
- [https://github.com/evankarageorgos/hue](https://github.com/evankarageorgos/hue)
- [https://github.com/xuanli199/xuanli199.github.io](https://github.com/xuanli199/xuanli199.github.io)
- [https://github.com/oh-my-live2d/oh-my-live2d](https://github.com/oh-my-live2d/oh-my-live2d)
- [https://github.com/GoodManWEN/GoodManWEN.github.io](https://github.com/GoodManWEN/GoodManWEN.github.io)
- [https://github.com/vivek9patel/vivek9patel.github.io](https://github.com/vivek9patel/vivek9patel.github.io)
- [https://codepen.io/Krishna1947/pen/KKgZgLd](https://codepen.io/Krishna1947/pen/KKgZgLd)
- [https://github.com/puruvj/macos-web](https://github.com/puruvj/macos-web)

Resourse from:
[https://macosicons.com/#/](https://macosicons.com/#/)

## Obsidian plugins

`blog/` is an Obsidian vault. This repository does not track `blog/.obsidian/`, including plugin binaries, themes, and `community-plugins.json`. [HesObsidianManager](https://github.com/HesKnowledgeOrg/HesObsidianManager) installs them. The command is `hom`, and it runs from that repository, not from this website.

On a machine that already binds this vault as `blog`:

```text
cd HesObsidianManager
npm run hom -- list
npm run hom -- pull
npm run hom -- diff --vault blog
npm run hom -- apply --vault blog
npm run hom -- check --vault blog
```

The profile is `blog`. It enables Advanced Canvas, Dataview, Editing Toolbar, File Preview, Mind Map, Code Preview, Excalidraw, and Pandoc Plugin. That profile, the plugin catalogs, and `registry/plugins.lock.json` live in the private submodule [HesObsidianProfiles](https://github.com/HesKnowledgeOrg/HesObsidianProfiles). Run `diff` before `apply`. Close Obsidian first when the command needs to change the enable list.

See also [REPO_SYNC_GUIDELINES.md](REPO_SYNC_GUIDELINES.md) for what this website repository does and does not commit.
