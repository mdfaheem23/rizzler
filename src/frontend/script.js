button = document.querySelector(".button")
input = document.querySelector('.searchbar')
answer = document.querySelector('.response')
const randomuuid = crypto.randomUUID()
sendMessage = async(e)=>{
    e.preventDefault()
    const message = input.value;
    input.value = ""
    answer.textContent = "Thinking . . ."
    try{
    const response = await fetch("http://127.0.0.1:8000/hello",{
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
        response.textContent = "INternal Error"
    }
};


button.addEventListener("click",sendMessage)

input.addEventListener("keydown",async(e)=>{
    if(e.key=="Enter"){
        sendMessage(e);
    }
})