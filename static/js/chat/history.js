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
const confirm_modal = new ConfirmModal();
const rename_modal  = new InputModal(Modal.SIZE.XXSMALL);
rename_modal.set_title("名前の変更");
rename_modal.input("新しいチャット名","name");
rename_modal.yes_btn.classList.add("button");
rename_modal.yes_btn.classList.add("is-primary");
rename_modal.no_btn.classList.add("button");
rename_modal.no_btn.classList.add("is-danger");
const search_modal  = new InputModal(Modal.SIZE.XXSMALL);
search_modal.set_title("チャット検索");
search_modal.input("検索文字","words");
search_modal.yes_btn.classList.add("button");
search_modal.yes_btn.textContent = "検索";
search_modal.yes_btn.classList.add("is-primary");
search_modal.no_btn.classList.add("button");
search_modal.no_btn.classList.add("is-danger");
const result_modal = new Modaless();
result_modal.set_title("検索結果");
result_modal.set_no_button(()=>{},"閉じる");
result_modal.index = document.createElement("div");
result_modal.index.classList.add("result-frame");
result_modal.body.appendChild(result_modal.index);

document.addEventListener("DOMContentLoaded", async ()=>{
    // WSのinfoイベントハンドラーを定義
    ws.info = async (data)=>{
        if(data?.current_chat_id){
            console.log("current_stream",data);
            submit.dataset.id = data.current_chat_id;
            const chat = await rd.fetchPOST(url_for("chat.title"),{id:submit.dataset.id,messages:ch.messages});
            ei.insert([chat]);
            ei.draw();
        }
    }
    // ストリーミングで取得したデータのイベントハンドラーを定義
    rd.streamer = (data)=>{
        ch.current_frame.innerHTML = ch.sanitize(data);
    };

    question.placeholder = whatday.get_today_meanning_text();
    submit.addEventListener("click", async ()=>{
        const q = question.value;
        submit.classList.add("is-loading");
        console.log(q);
        ch.append(ch.ROLE.USER, q);
        question.value = "";
        const stream = rd.fetchPOST(url_for("chat.stream"),{id:submit.dataset.id,messages:ch.messages});
        const target = ch.append(ch.ROLE.AGENT, "");
        ch.draw();
        stream.then((response)=>{target.content = response;})
        submit.classList.remove("is-loading");
    });

    // ハンバーガーメニューの初期化
    // コンテキストメニューの追加
    const rna_btn = document.createElement("div");
    rna_btn.textContent = "名前の変更";
    rna_btn.addEventListener("click", async ()=>{
        rename_modal.show();
        const name = await rename_modal.confirm(()=>rename_modal.body.querySelector("input").value);
        console.log("name",name);
        if(name){
            const chat = await rd.fetchPOST(url_for("chat.update"),{id:ei.current_frame.dataset.id,name:name});
            console.log("chat",chat);
            if(chat){
                ei.insert([chat]);
                ei.draw();
            }
        }
    });
    ei.contextmenu.append(rna_btn);

    const del_btn = document.createElement("div");
    del_btn.textContent = "削除";
    del_btn.style.color = "red";
    del_btn.addEventListener("click", async ()=>{
        const response = await rd.fetchPOST(url_for("chat.delete"),{id:ei.current_frame.dataset.id});
        if(response?.result){
            console.log(response);
            ei.items = ei.items.filter(i=>i.id!=ei.current_frame.dataset.id);
            ei.draw();
        }else{
            emdl.show();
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
        search_btn.addEventListener("click", async ()=>{
            search_modal.show();
            const words = await search_modal.confirm(()=>search_modal.body.querySelector("input").value);
            if(words){
                const index = await rd.fetchPOST(url_for("chat.search"),{words:words});
                console.log(index);
                result_modal.index.innerHTML = "";
                for(const data of index){
                    console.log(data);
                    const a = document.createElement("a");
                    a.classList.add("search-result");
                    a.href = url_for("chat.history").replace("<chat_id>",data.id);
                    a.target = "_blank";
                    a.textContent = `${data.name}:${data.id}`;
                    result_modal.index.appendChild(a);
                }
                result_modal.show();
            }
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
        if(frame.dataset.id == submit.dataset.id){
            frame.classList.add("active");
        }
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

    // メニューの項目追加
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
