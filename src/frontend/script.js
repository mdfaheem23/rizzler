button = document.querySelector(".button")
input = document.querySelector('.searchbar')
answer = document.querySelector('.response')

function generateUUID() {
    if (typeof crypto !== "undefined" && crypto.randomUUID) {
        return crypto.randomUUID();
    }
    return Date.now().toString(36) + Math.random().toString(36).slice(2);
}

const randomuuid = generateUUID();

const BASE_URL =
    (location.hostname === "localhost" || location.hostname === "127.0.0.1")
        ? "http://127.0.0.1:8000"
        : "/api";

sendMessage = async(e)=>{
    e.preventDefault()
    const message = input.value;
    input.value = ""
    answer.textContent = "Thinking . . ."
    try{
    const response = await fetch(`${BASE_URL}/hello`,{
        method:"POST",
        headers:{
            "Content-Type":"application/json"
        },
        body:JSON.stringify({"message":message,
            "thread_id": randomuuid
        })
    });
    console.log("The Request has been Done",response);
    const data = await response.json();
    answer.textContent = data.message;
    }
    catch(error){
        answer.textContent = "Internal Error"
    }
};


button.addEventListener("click",sendMessage)

input.addEventListener("keydown",async(e)=>{
    if(e.key=="Enter"){
        sendMessage(e);
    }
})
