import { useState } from "react";

function App() {

  const [message, setMessage] = useState("");
  const [response, setResponse] = useState("");

  const sendMessage = async () => {

    const res = await fetch("http://127.0.0.1:8000/chat", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        message: message,
      }),
    });

    const data = await res.json();

    setResponse(data.ai_response);
  };

  return (
    <div style={{ padding: "40px", fontFamily: "Arial" }}>
      <h1>Voice AI Healthcare Agent</h1>

      <input
        type="text"
        placeholder="Talk to AI..."
        value={message}
        onChange={(e) => setMessage(e.target.value)}
        style={{
          width: "400px",
          padding: "10px",
          fontSize: "16px",
        }}
      />

      <br /><br />

      <button
        onClick={sendMessage}
        style={{
          padding: "10px 20px",
          fontSize: "16px",
        }}
      >
        Send
      </button>

      <br /><br />

      <h3>AI Response:</h3>

      <div
        style={{
          background: "#f1f1f1",
          padding: "20px",
          width: "500px",
          borderRadius: "10px",
        }}
      >
        {response}
      </div>
    </div>
  );
}

export default App;