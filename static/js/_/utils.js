console.log("utils.js is called.");

/**
 * アイテムを列挙するオブジェクト
 * id,updated_atの辞書型データである場合有効
 */
class EnumItems{

    constructor(selector="boyd"){
        this.selector = selector;
        this.parent   = document.querySelector(selector);
        this.items    = [];
        this.src      = "/static/img/_/three-dots.svg";

        /**
         * 描画時のハンドラー (a)=>{} を定義する
         */
        this.drawer = (a)=>{console.log(a);}; 
    }

    /**
     * IDによる検索
     * @param {*} id 
     * @returns 
     */
    find(id){
        return this.items.find((v)=>v.id==id);
    }

    /**
     * 更新日時によるソート
     */
    sort(){
        this.items = this.items.sort((a,b) => new Date(b.updated_at) - new Date(a.updated_at));
        return this.items;
    }

    /**
     * データの挿入(IDの重複は上書き)
     * @param {Array} item_list 
     * @returns 
     */
    insert(item_list){
        const map = new Map();
        const target = [...this.items, ...item_list].forEach(item => map.set(item.id, item));
        this.items = Array.from(map.values());
        return this.sort();
    }

    /**
     * データのDOM描画
     * ```
     * <div id="{{this.selector}}">
     * {{ for item in this.items}}
     *  <a>
     *      <div>{{item.name}}</div>
     *      <img src="this.src" />
     *  </a>
     * {{ endfor }}
     * </div>
     * ```
     */
    draw(){
        this.parent.innerHTML = "";
        this.parent.classList.add("--enum-items");
        for(const item of this.items){
            const frame = document.createElement("div");
            frame.classList.add("--item-frame");
            for(const k of Object.keys(item)){
                if(["string","number"].includes(typeof(item[k]))){
                    frame.dataset[k] = item[k];
                }
            }
            const name  = document.createElement("a");
            name.classList.add("--item-name");
            name.textContent = item.name || "No Title";
            const dots  = document.createElement("img");
            dots.classList.add("--item-dots");
            dots.src = this.src;
            frame.appendChild(name);
            frame.appendChild(dots);
            if(typeof(this.drawer) == "function"){
                this.drawer(frame);
            }

            this.parent.appendChild(frame);
        }
        return this.parent;
    }
}
