/* ================= EXISTING CODE (UNCHANGED) ================= */

let chart;

document.getElementById("form").addEventListener("submit", async function(e){
    e.preventDefault();

    const data = Object.fromEntries(new FormData(this).entries());

    const res = await fetch("/predict", {
        method:"POST",
        headers:{"Content-Type":"application/json"},
        body:JSON.stringify(data)
    });

    const result = await res.json();

    document.getElementById("result").innerHTML =
        result.result + " (" + result.confidence + "%)";

    if(chart) chart.destroy();

    chart = new Chart(document.getElementById("chart"), {
        type:"doughnut",
        data:{
            labels:["Approved","Rejected"],
            datasets:[{
                data:[result.confidence, 100-result.confidence]
            }]
        }
    });
});


document.getElementById("uploadForm").addEventListener("submit", async function(e){
    e.preventDefault();

    const formData = new FormData(this);

    const res = await fetch("/upload", {
        method:"POST",
        body:formData
    });

    const data = await res.json();

    document.getElementById("output").innerText =
        JSON.stringify(data, null, 2);
});


/* ================= NEW PROFESSIONAL FEATURES ================= */

// 🔥 Loading indicator
function showLoading() {
    document.getElementById("result").innerHTML = "⏳ Processing...";
}

// 🔥 Enhanced prediction handling
document.getElementById("form").addEventListener("submit", async function(e){
    showLoading();
});

// 🔥 Result styling (color based)
function styleResult(resultText) {
    const resultBox = document.getElementById("resultBox");

    if(resultText.includes("Approved")){
        resultBox.style.background = "#d4edda";
        resultBox.style.color = "#155724";
    } else {
        resultBox.style.background = "#f8d7da";
        resultBox.style.color = "#721c24";
    }
}

// 🔥 Enhance existing result update
document.getElementById("form").addEventListener("submit", async function(e){
    setTimeout(() => {
        const resultText = document.getElementById("result").innerText;
        styleResult(resultText);
    }, 500);
});

// 🔥 Add Bar Chart (extra insight)
function createBarChart(confidence){
    new Chart(document.createElement("canvas"), {
        type: "bar",
        data: {
            labels: ["Confidence"],
            datasets: [{
                label: "Model Confidence %",
                data: [confidence]
            }]
        }
    });
}

// 🔥 Improve Chart Appearance
function updateChart(confidence){
    if(chart) chart.destroy();

    chart = new Chart(document.getElementById("chart"), {
        type:"doughnut",
        data:{
            labels:["Approved","Rejected"],
            datasets:[{
                data:[confidence, 100-confidence]
            }]
        },
        options:{
            plugins:{
                legend:{
                    position:"bottom"
                }
            }
        }
    });
}

// 🔥 Override chart with improved version
document.getElementById("form").addEventListener("submit", async function(e){
    const res = await fetch("/predict", {
        method:"POST",
        headers:{"Content-Type":"application/json"},
        body:JSON.stringify(Object.fromEntries(new FormData(this).entries()))
    });

    const result = await res.json();

    updateChart(result.confidence);
    createBarChart(result.confidence);
});

// 🔥 CSV Table View (instead of raw JSON)
document.getElementById("uploadForm").addEventListener("submit", async function(e){
    e.preventDefault();

    const formData = new FormData(this);

    const res = await fetch("/upload", {
        method:"POST",
        body:formData
    });

    const data = await res.json();

    let table = "<table border='1'><tr>";

    // headers
    for(let key in data[0]){
        table += "<th>" + key + "</th>";
    }
    table += "</tr>";

    // rows
    data.forEach(row => {
        table += "<tr>";
        for(let key in row){
            table += "<td>" + row[key] + "</td>";
        }
        table += "</tr>";
    });

    table += "</table>";

    document.getElementById("output").innerHTML = table;
});

// 🔥 Error Handling (global)
window.addEventListener("error", function(e){
    console.error("Global Error:", e.message);
});
function predictLoan() {
    console.log("Function working ✅");
}