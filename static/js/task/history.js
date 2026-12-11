const hamburger_button = document.querySelector("#hamburger-button");
const hamburger = document.querySelector(".hamburger");
hamburger_button.addEventListener("click",(e)=>{
    const status = hamburger_button.dataset.status;
    if(status =="close"){
        hamburger_button.dataset.status = "open";
    }else{
        hamburger_button.dataset.status = "close";
    }
    hamburger.dataset.status = hamburger_button.dataset.status;
});

const question = document.querySelector("#question");
const submit   = document.querySelector("#submit");
const chat     = document.querySelector("#chat-history");
const ch       = new ChatHistory("#chat-history");
const rd       = new RequestData();
const ei       = new EnumItems(".hamburger");
const confirm_modal = new ConfirmModal();
const rename_modal  = new Modal(Modal.SIZE.XSMALL);
rename_modal.set_title("名前の変更");
rename_modal.set_body(document.createElement("input"));

ei.contextmenu = new ContextModal();
ei.contextmenu.set_title("履歴操作");

document.addEventListener("DOMContentLoaded", async ()=>{
    // WSのinfoイベントハンドラーを定義
    ws.info = (data)=>{
        if(data?.current_chat_id){
            console.log("current_stream",data);
            submit.dataset.id = data.current_task_id;
        }
    }

    ws.on("elicitation_request", async (data)=>{
        console.log(data);
        confirm_modal.show(data.messages);
        await confirm_modal.confirm();
        const approved = confirm_modal.result;
        console.log("approved",approved);
        ws.emit("elicitation_response", {
            id: data.id,
            action: approved ? "accept" : "decline",
            values: {
                approved: approved,
            },
        });
    });

    ws.on("elicitation_received", (data)=>{
        console.log(data);
    });

    submit.addEventListener("click", async ()=>{
        const q = question.value;
        submit.classList.add("is-loading");
        console.log(q);
        ch.append(ch.ROLE.USER, q);
        ch.append(ch.ROLE.AGENT, "");
        ch.draw();
        question.value = "";
        try{
            const response = await rd.fetchPOST(url_for("task.create"),{id:submit.dataset.id,messages:ch.messages});
            console.log(response);
            ch.messages = response.messages;
            ch.draw();
            const task = await rd.fetchPOST(url_for("task.title"),{id:submit.dataset.id,messages:ch.messages})
            ei.insert([task]);
            ei.draw();
        }catch(e){
            console.error(e);
            //失敗したら初期化
            ch.messages = [];
            ch.draw();
        }
        submit.classList.remove("is-loading");
    });

    // ハンバーガーメニューの初期化
    
    // コンテキストメニューの追加
    const rna_btn = document.createElement("div");
    rna_btn.textContent = "名前の変更";
    rna_btn.addEventListener("click", async ()=>{
        rename_modal.show();
        const name = await rename_modal.confirm(()=>rename_modal.body.querySelector("input").value);
        if(name){
            const task = await rd.fetchPOST(url_for("task.update"),{id:ei.current_frame.dataset.id,name:name});
            if(task){
                ei.insert([task]);
                ei.draw();
            }
        }
    });
    ei.contextmenu.append(rna_btn);

    const del_btn = document.createElement("div");
    del_btn.textContent = "削除";
    del_btn.style.color = "red";
    del_btn.addEventListener("click", async ()=>{
        const response = await rd.fetchPOST(url_for("task.delete"),{id:ei.current_frame.dataset.id});
        if(response?.result){
            console.log(response);
            ei.items = ei.items.filter(i=>i.id!=ei.current_frame.dataset.id);
            ei.draw();
        }else{
            emdl.show(response.messages);
        }
    });
    ei.contextmenu.append(del_btn);

    // ヘッダーの初期化
    ei.header = (head) => {
        console.log("head",head);
        const create_btn = document.createElement("div");
        create_btn.classList.add("--item-frame");
        create_btn.classList.add("button");
        create_btn.classList.add("is-primary")
        create_btn.textContent = "新規作成";
        create_btn.addEventListener("click",()=>{
            window.location.href = url_for("task.history").replace("<task_id>","new");
        })
        const search_btn = document.createElement("div");
        search_btn.classList.add("--item-frame");
        search_btn.classList.add("button");
        search_btn.classList.add("is-primary");
        search_btn.textContent = "履歴検索"
        search_btn.addEventListener("click",()=>{
            emdl.show("未実装");
        });
        head.appendChild(create_btn);
        head.appendChild(search_btn);
    }

    // ボディの初期化
    ei.drawer = (frame) => {
        const item_name = frame.querySelector(".--item-name");
        item_name.href = url_for("task.history").replace("<task_id>",frame.dataset.id);
        const item_dots = frame.querySelector(".--item-dots");
        item_dots.addEventListener("click",(e)=>{
            ei.contextmenu.show(e.clientX,e.clientY);
            ei.current_frame = frame;
        });
    }

    // フッターの初期化
    ei.footer = (foot) => {
        console.log("foot",foot);
        const reload_btn = document.createElement("div");
        reload_btn.classList.add("--item-frame");
        reload_btn.classList.add("button");
        reload_btn.classList.add("is-dark");
        reload_btn.textContent = "▼";
        reload_btn.addEventListener("click",()=>{
            // 
        });
        foot.appendChild(reload_btn);
    }

    const items = await rd.fetchGET(url_for("task.index"));
    console.log(items);
    ei.insert(items);
    ei.draw();

    // IDが定義済みの場合はそのデータを取得する
    if(submit.dataset.id){
        const task = await rd.fetchGET(url_for("task.read").replace("<task_id>",submit.dataset.id));
        console.log(task);
        ch.messages = task.messages;
        ch.draw();
    }

});
