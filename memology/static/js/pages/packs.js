var packs = []
document.addEventListener("alpine:init", () => {
    Alpine.data("packListData", (() => {
        return {
            canRefresh: true,
            packs: [],
            refresh() {
                this.canRefresh = false
                setTimeout(() => { this.canRefresh = true }, 1000)
                API.getPacks("", uuid).then((p) => { packs = this.packs = p })
            },
        }
    }))
    Alpine.data("creatorData", (() => {
        return {
            show: false,
            name: "",
            tags: "",
            desc: "",
            create() {
                API.createPack(this.name, this.tags, this.desc).then((id) => {
                    window.dispatchEvent("refresh-list", {});
                    window.dispatchEvent("select-pack", { id: id });
                });
            },
        }
    }))
    Alpine.data("packData", (() => {
        return {
            id: -1,
            show: false,
            name: "",
            tags: "",
            desc: "",
            cards1: [],
            cards2: [],
            async setPack(pid) {
                this.id = pid;
                var res = await API.getPack(id);
                if ('error' in res) {

                }
                else {
                    this.show = true;
                    this.name = res.name;
                    this.tags = res.tags.join();
                    this.desc = res.desc;
                    for (let i = 0; i < res.cnt_2; i++) {
                        this.cards2.append({ url: `/api/v0/packs/${this.id}/cards1/${i + 1}` })
                    }
                    for (let i = 0; i < res.cnt_2; i++) {
                        res = await fetch(`/api/v0/packs/${this.id}/cards2/${i + 1}`)
                        this.cards2.append({ text: await res.text() })
                    }
                }
            },
            update() {
                API.updatePack(author = uuid).then(() => window.dispatchEvent("refresh-list", {}));
            },
        }
    }))
})  