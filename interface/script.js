



const form = document.querySelector(".input-bar");
const textarea = document.querySelector(".input-bar textarea");
form.addEventListener("submit",send);

textarea.addEventListener("keydown", (event) => {

    if (event.key === "Enter") {
        if (!event.shiftKey) {
            event.preventDefault();
            form.requestSubmit();
        }
    }
});

async function send(event) {
    event.preventDefault();

    const chat = document.querySelector(".chat");
    const message = textarea.value.trim();

    

    if (!message){
        return;
    }
    
    textarea.value = "";

    const bubble = document.createElement("div");
    bubble.className = "message user";
    bubble.textContent = message;
    chat.append(bubble);

    chat.scrollTop = chat.scrollHeight;

    const res = await fetch("/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json"},
        body: JSON.stringify({message: message})
    });

    const data = await res.json();

    addVergilMessage(data.reply);
    

}

function addVergilMessage(text) {

    const chat = document.querySelector(".chat");

    const bubble = document.createElement("div");

    const avatar = document.createElement("img");

    avatar.className = "avatar";
    avatar.src = "assets/logo_circle.svg";
    avatar.alt = "Vergil Avatar";


    bubble.className = "message vergil";
    bubble.textContent = text;


    const message = document.createElement("div");

    message.className = "message-row";
    message.append(avatar, bubble);

    chat.append(message);


    chat.scrollTop = chat.scrollHeight;
}