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

document.addEventListener("DOMContentLoaded",()=>{
    // WSのinfoイベントハンドラーを定義
    ws.info = (data)=>{
        if(data?.current_chat_id){
            console.log("current_stream",data);
            submit.dataset.id = data.current_task_id;
        }
    }

    submit.addEventListener("click", async ()=>{
        const q = question.value;
        submit.classList.add("is-loading");
        console.log(q);
        ch.append(ch.ROLE.USER, q);
        ch.append(ch.ROLE.AGENT, "");
        ch.draw();
        question.value = "";
        try{
            const response = await rd.fetchPOST(submit.dataset.url,{id:submit.dataset.id,messages:ch.messages,ask:q});
            console.log(response);
            ch.messages = response.messages;
            ch.draw();
        }catch(e){
            console.error(e);
            //失敗したら初期化
            ch.messages = [];
            ch.draw();
        }
        submit.classList.remove("is-loading");
    });
});
