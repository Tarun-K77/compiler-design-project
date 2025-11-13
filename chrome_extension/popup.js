document.getElementById("check").addEventListener("click", async () => {
  const url = document.getElementById("url").value.trim();
  const resultP = document.getElementById("result");

  if (!url) {
    resultP.textContent = "Please enter a URL.";
    resultP.className = "result";
    return;
  }

  resultP.textContent = "Checking...";
  resultP.className = "result";

  try {
    const res = await fetch("http://127.0.0.1:5000/analyze", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url })
    });

    const data = await res.json();

    if (data.error) {
      resultP.textContent = "Error: " + data.error;
      resultP.className = "result phish";
      return;
    }

    if (data.phishing) {
      resultP.innerHTML = `⚠ Phishing Detected<br>
        Safety Score: <b>${data.safety_score}%</b><br>
        Phishing Probability: <b>${data.phishing_probability}%</b>`;
      resultP.className = "result phish";
    } else {
      resultP.innerHTML = `✅ Safe URL<br>
        Safety Score: <b>${data.safety_score}%</b><br>
        Phishing Probability: <b>${data.phishing_probability}%</b>`;
      resultP.className = "result safe";
    }
  } catch (err) {
    resultP.textContent = "Error connecting to backend.";
    resultP.className = "result phish";
  }
});
