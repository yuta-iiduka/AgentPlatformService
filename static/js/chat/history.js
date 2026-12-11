// AIチャットごとのCRUD
// AIメッセージごとのCRUD

const whatday = new WhatDay();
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
ei.contextmenu = new ContextModal();
ei.contextmenu.set_title("履歴操作");

document.addEventListener("DOMContentLoaded", async ()=>{
    // WSのinfoイベントハンドラーを定義
    ws.info = (data)=>{
        if(data?.current_chat_id){
            console.log("current_stream",data);
            submit.dataset.id = data.current_chat_id;
        }
    }
    // ストリーミングで取得したデータのイベントハンドラーを定義
    rd.streamer    = (data)=>{
        ch.current_frame.innerHTML = ch.sanitize(data);
    }

    question.placeholder = whatday.get_today_meanning_text();
    submit.addEventListener("click", async ()=>{
        const q = question.value;
        submit.classList.add("is-loading");
        console.log(q);
        ch.append(ch.ROLE.USER, q);
        const target = ch.append(ch.ROLE.AGENT, "");
        ch.draw();
        question.value = "";
        const response = await rd.fetchPOST(url_for("chat.stream"),{id:submit.dataset.id,messages:ch.messages});
        target.content = response;
        submit.classList.remove("is-loading");
        const chat     = await rd.fetchPOST(url_for("chat.title"),{id:submit.dataset.id,messages:ch.messages});
        ei.insert([chat]);
        ei.draw();
    });

    // ハンバーガーメニューの初期化
    const del_btn = document.createElement("div");
    del_btn.textContent = "削除";
    del_btn.addEventListener("click", async ()=>{
        console.log("click");
        const result = await rd.fetchPOST(url_for("chat.delete"),{id:ei.current_frame.dataset.id});
        if(result?.messages){
            amdl.show(result.messages);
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
            window.location.href = url_for("chat.history").replace("<chat_id>","new");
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
        item_name.href = url_for("chat.history").replace("<chat_id>",frame.dataset.id);
        const item_dots = frame.querySelector(".--item-dots");
        item_dots.addEventListener("click",(e)=>{
            console.log("click");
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

    const items = await rd.fetchGET(url_for("chat.index"));
    console.log(items);
    ei.insert(items);
    ei.draw();

    // IDが定義済みの場合はそのデータを取得する
    if(submit.dataset.id){
        const chat = await rd.fetchGET(url_for("chat.read").replace("<chat_id>",submit.dataset.id));
        console.log(chat);
        ch.messages = chat.messages;
        ch.draw();
    }
});
