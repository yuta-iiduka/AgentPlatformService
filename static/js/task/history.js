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

    ei.drawer = (frame) => {
        const item_name = frame.querySelector(".--item-name");
        item_name.href = url_for("task.history").replace("<task_id>",frame.dataset.id);
        const item_dots = frame.querySelector(".--item-dots");
        item_dots.addEventListener("click",()=>{
            console.log("click");
        });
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
