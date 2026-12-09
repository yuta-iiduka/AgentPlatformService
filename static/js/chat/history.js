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
        const response = await rd.fetchPOST(submit.dataset.url,{id:submit.dataset.id,messages:ch.messages});
        target.content = response;
        submit.classList.remove("is-loading");
    });

    ei.drawer = (frame) => {
        const item_name = frame.querySelector(".--item-name");
        item_name.href = url_for("chat.history").replace("<chat_id>",frame.dataset.id);
        const item_dots = frame.querySelector(".--item-dots");
        item_dots.addEventListener("click",()=>{
            console.log("click");
        });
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
