console.log("utils.js is called.");

/**
 * アイテムを列挙するオブジェクト
 * id,name,updated_atの辞書型データである場合有効
 */
class EnumItems{

    constructor(selector="body"){
        if(typeof(selector) == "string"){
            this.selector = selector;
            this.parent   = document.querySelector(selector);
        }else{
            this.selector = selector.id;
            this.parent   = selector;
        }
        this.items    = [];
        this.src      = "/static/img/_/three-dots.svg";

        /**
         * ヘッダーのハンドラー (a)=>{} を定義する
         */
        this.header = (head)=>{console.log(head);}; 
        /**
         * ボディのハンドラー (a)=>{} を定義する
         */
        this.drawer = (body)=>{console.log(body);}; 
        /**
         * フッターのハンドラー (a)=>{} を定義する
         */
        this.footer = (foot)=>{console.log(foot);}; 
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
        [...this.items, ...item_list].forEach(item => map.set(item.id, item));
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
        // head
        const head = document.createElement("div");
        head.classList.add("--item-head");
        if(typeof(this.header) == "function"){
            this.header(head);
        }
        this.parent.appendChild(head);

        // body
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

        // foot
        const foot = document.createElement("div");
        foot.classList.add("--item-foot");
        if(typeof(this.footer) == "function"){
            this.footer(foot);
        }
        this.parent.appendChild(foot);
        return this.parent;
    }
}

/**
 * idを含むデータに対応したテーブルのラッパークラス
 */
class EnumTable extends EnumItems{
    constructor(selector=".table"){
        super(selector);
        this._keys = [];

        /**
         * ヘッダーのハンドラー (a)=>{} を定義する
         */
        this.header = (tr)=>{console.log(tr);}; 
        /**
         * ボディのハンドラー (a)=>{} を定義する
         */
        this.drawer = (tr)=>{console.log(tr);}; 
        /**
         * フッターのハンドラー (a)=>{} を定義する
         */
        this.footer = (tr)=>{console.log(tr);}; 
    }

    keys(key_list){
        this._keys = key_list;
    }

    /**
     * データの挿入(IDの重複は上書き)
     * @param {Array} item_list 
     * @returns 
     */
    insert(item_list){
        const sorted_item_list = [];
        for(const item of item_list){
            const sorted_item = {}
            for(const k of this._keys){
                sorted_item[k] = item[k];
            }
            sorted_item_list.push(sorted_item)
        }
        return super.insert(sorted_item_list);
    }

    /**
     * 更新日時によるソート
     */
    sort(){
        this.items = this.items.sort((a,b) => new Date(b.id) - new Date(a.id));
        return this.items;
    }

    draw(){
        this.parent.innerHTML = "";
        // head
        const head = document.createElement("thead");
        head.classList.add("--item-thead");
        this.parent.appendChild(head);
        const head_tr = document.createElement("tr");
        head.appendChild(head_tr);
        for(const k of this._keys){
            const th = document.createElement("th");
            th.textContent = k;
            head_tr.appendChild(th);
        }
        if(typeof(this.header) == "function"){
            this.header(head_tr);
        }

        // body
        const body = document.createElement("tbody");
        body.classList.add("--item-tbody");
        this.parent.appendChild(body);
        for(const item of this.items){
            const tr = document.createElement("tr");
            tr.classList.add("--item-tr");
            for(const k of Object.keys(item)){
                const td = document.createElement("td");
                if(["string","number"].includes(typeof(item[k]))){
                    tr.dataset[k] = item[k];
                    td.textContent = item[k];
                    tr.appendChild(td);
                }else{
                    const empt = "-";
                    tr.dataset[k] = empt;
                    td.textContent = empt;
                    tr.appendChild(td);
                }
            }
            body.appendChild(tr);
            if(typeof(this.drawer) == "function"){
                this.drawer(tr);
            }
        }

        // foot
        const foot = document.createElement("tfoot");
        foot.classList.add("--item-tfoot");
        this.parent.appendChild(foot);
        const foot_tr = document.createElement("tr");
        if(typeof(this.footer) == "function"){
            this.footer(foot_tr);
        }
        return this.parent;
    }

}

class Toggle{

    constructor(selector="body"){
        this.parent = typeof(selector) == "string" ? document.querySelector(selector) : selector ;
        this.parent.classList.add("--toggle-frame");
        this.on     = document.createElement("button");
        this.off    = document.createElement("button");
        this.status = true;
        this.event  = {on:null,off:null}
    }

    build(event=null){
        if(event){this.event = event;}
        this.on.addEventListener("click",()=>{
            this.status = true;
            if(typeof(this.event.on) == "function"){
                this.event.on();
            }
            this.draw();
        });
        this.on.classList.add("--toggle-on");
        this.on.textContent = "ON";

        this.off.addEventListener("click",()=>{
            this.status = false;
            if(typeof(this.event.on) == "function"){
                this.event.off();
            }
            this.draw();
        });
        this.off.classList.add("--toggle-off");
        this.off.textContent = "OFF";
        this.parent.appendChild(this.on);
        this.parent.appendChild(this.off);
    }

    draw(){
        if(this.status){
            this.on.classList.remove("active");
            this.off.classList.add("active");
        }else{
            this.on.classList.add("active");
            this.off.classList.remove("active");
        }
    }
}