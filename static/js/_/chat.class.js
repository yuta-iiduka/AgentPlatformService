// purify.min.js, maked.min.jsに依存

class ChatHistory{
    static ROLE = {USER:"user",SYSTEM:"system",AGENT:"agent",ASSISTANT:"assistant",TOOL:"tool"}
    constructor(selector="body"){
        this.parent = document.querySelector(selector);
        this.messages = [];
        this.ROLE = {...ChatHistory.ROLE};
        this.current_frame = null;
    }

    append(role="user",content="こんにちは！",images=[]){
        const data = {role:role,content:content,images:images};
        this.messages.push(data);
        return data;
    }

    draw(){
        this.parent.innerHTML = "";
        for(const history of this.messages){
            const f = this.frame(history.role, history.content, history?.images);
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

    frame(role="user",content=""){
        const dom = document.createElement("div");
        dom.classList.add("--chat-history");
        dom.dataset.role = role;
        const rol = document.createElement("div");
        rol.classList.add("--chat-role");
        const mes = document.createElement("div");
        mes.classList.add("--chat-content");
        if(content !== "" && content !== undefined && content !== null){
            mes.innerHTML= this.sanitize(content);
        }
        dom.appendChild(rol);
        dom.appendChild(mes);
        return dom;
    }

    init_input(){
        this.files_input = document.createElement("input");
        this.files_input.classList.add("--chat-files-input");
        this.files_input.type = "files";
        this.files_input.multiple = true;
        // this.files_input.addEventListener("click",(e)=>{
        //     this.files_input.value = "";
        // })
        this.files_input.addEventListener("change",(e)=>{
            ch.draw();
        });
        this.images_input = document.createElement("input");
        this.images_input.classList.add("--chat-images-input");
        this.images_input.type = "files";
        this.images_input.multiple = true;
        this.images_input.accept = "image/*";
        // this.images_input.addEventListener("click",(e)=>{

        // });
        this.images_input.addEventListener("change",(e)=>{
            ch.draw();
        });
        document.body.appendChild(this.files_input);
        document.body.appendChild(this.images_input);
    }

    pick_files(){
        this.files_input.click();
    }

    pick_images(){
        this.images_input.click();
    }

    file(binary){

    }

    image(binary){

    }

}
