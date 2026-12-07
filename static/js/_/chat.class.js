// purify.min.js, maked.min.jsに依存

class ChatHistory{
    static ROLE = {USER:"user",SYSTEM:"system",AGENT:"agent",ASSISTANT:"assistant",TOOL:"tool"}
    constructor(selector="body"){
        this.parent = document.querySelector(selector);
        this.messages = [];
        this.ROLE = {...ChatHistory.ROLE};
        this.current_frame = null;
    }

    append(role="user",message="こんにちは！"){
        const data = {role:role,content:message};
        this.messages.push(data);
        return data;
    }

    draw(){
        this.parent.innerHTML = "";
        for(const history of this.messages){
            const f = this.frame(history.role, history.content);
            this.parent.appendChild(f);
            this.current_frame = f.querySelector(".chat-message");
        }
    }

    /**
     * purify.min.js, maked.min.jsに依存
     * @param {String} markdown 
     * @returns 
     */
    sanitize(markdown){
        return DOMPurify.sanitize(marked.parse(markdown));
    }

    frame(role="user",message=""){
        const dom = document.createElement("div");
        dom.classList.add("chat-history");
        dom.dataset.role = role;
        const rol = document.createElement("div");
        rol.classList.add("chat-role");
        const mes = document.createElement("div");
        mes.classList.add("chat-message");
        if(message !== "" && message !== undefined && message !== null){
            mes.innerHTML= this.sanitize(message);
        }
        dom.appendChild(rol);
        dom.appendChild(mes);
        return dom;
    }
}
