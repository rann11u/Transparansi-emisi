// =====================================
// GLOBAL CHART
// =====================================

let trendChart = null;

let comparisonChart = null;

// =====================================
// COUNTER ANIMATION
// =====================================

function animateValue(
    elementId,
    endValue,
    duration = 1500
) {

    const element =
        document.getElementById(elementId);

    if (!element) return;

    let startValue = 0;

    const increment =
        endValue / 60;

    const timer =
        setInterval(() => {

            startValue += increment;

            if (startValue >= endValue) {

                startValue = endValue;

                clearInterval(timer);
            }

            element.innerText =
                Number(startValue)
                .toLocaleString(
                    "id-ID",
                    {
                        maximumFractionDigits: 2
                    }
                );

        }, duration / 60);
}

// =====================================
// HEALTH STATUS
// =====================================

function getHealthStatus(score) {

    if (score >= 80) {

        return "Excellent";
    }

    if (score >= 60) {

        return "Moderate";
    }

    if (score >= 40) {

        return "Warning";
    }

    return "Critical";
}

// =====================================
// NATIONAL STATUS
// =====================================

function buildNationalStatus(score) {

    const element =
        document.getElementById(
            "nationalStatus"
        );

    if (!element) return;

    let text = "";

    if (score >= 80) {

        text =
            "🇮🇩 Kondisi lingkungan nasional berada pada kategori sehat dan stabil.";

    } else if (score >= 60) {

        text =
            "⚠️ Kondisi lingkungan nasional memerlukan perhatian moderat.";

    } else if (score >= 40) {

        text =
            "🚨 Risiko lingkungan meningkat akibat emisi dan polusi.";

    } else {

        text =
            "☠️ Kondisi lingkungan nasional berada pada tingkat kritis.";
    }

    element.innerText = text;
}

// =====================================
// LOAD ENVIRONMENT
// =====================================

async function loadEnvironment() {

    try {

        const response =
            await fetch(
                "/api/environment"
            );

        const data =
            await response.json();

        console.log(
            "Environment Data:",
            data
        );

        // =================================
        // KPI
        // =================================

        animateValue(
            "healthScore",
            Number(
                data.environmental_health_score
            )
        );

        document.getElementById(
            "healthStatus"
        ).innerText =
            getHealthStatus(
                data.environmental_health_score
            );

        document.getElementById(
            "healthBar"
        ).style.width =
            data.environmental_health_score
            + "%";

        animateValue(
            "avgPm25",
            Number(data.avg_pm25)
        );

        animateValue(
            "avgCo2",
            Number(data.avg_co2)
        );

        animateValue(
            "criticalRegions",
            Number(data.critical_regions)
        );

        animateValue(
            "safeRegions",
            Number(data.safe_regions)
        );

        animateValue(
            "sustainabilityIndex",
            Number(
                data.environmental_health_score
            )
        );

        buildNationalStatus(
            data.environmental_health_score
        );

        // =================================
        // CHARTS
        // =================================

        if (data.trend) {

            buildChart(
                data.trend
            );

            buildComparisonChart(
                data
            );
        }

        // =================================
        // RISK REGION
        // =================================

        if (
            data.top_risk_regions
        ) {

            buildRisk(
                data.top_risk_regions
            );
        }

        // =================================
        // CORRELATION
        // =================================

        buildCorrelation(data);

        // =================================
        // VEHICLE MONITORING
        // =================================

        if (
            data.vehicle_monitoring
        ){

            buildVehicleMonitoring(
                data.vehicle_monitoring
            );
        }

    }

    catch (error) {

        console.error(
            "Environment Error:",
            error
        );

    }
}

// =====================================
// LOAD GEMINI INSIGHT
// =====================================

async function loadInsight() {

    try {

        const response =
            await fetch(
                "/api/insight"
            );

        const data =
            await response.json();

        document.getElementById(
            "aiInsight"
        ).innerHTML =

        `

        <div class="ai-report">

            ${data.insight}

        </div>

        `;

    }

    catch (error) {

        console.error(
            "Insight Error:",
            error
        );

    }
}

// =====================================
// STATUS CLASS
// =====================================

function getStatusClass(status) {

    if (
        status === "Critical"
    ) {

        return "critical";
    }

    if (
        status === "Warning"
    ) {

        return "warning";
    }

    return "safe";
}

// =====================================
// TOP RISK REGION
// =====================================

function buildRisk(regions) {

    let html = "";

    regions.forEach(region => {

        html += `

        <div class="risk-card">

            <h3>

                ${region.wilayah}

            </h3>

            <p>

                ${region.provinsi}

            </p>

            <p>

                AEIS Score:
                <strong>

                    ${region.aeis_score}

                </strong>

            </p>

            <span
                class="
                risk-status
                ${getStatusClass(
                    region.status_udara
                )}
                "
            >

                ${region.status_udara}

            </span>

        </div>

        `;
    });

    document.getElementById(
        "riskRegions"
    ).innerHTML = html;
}

// =====================================
// TREND CHART
// =====================================

function buildChart(trend) {

    const canvas =
        document.getElementById(
            "trendChart"
        );

    const ctx =
        canvas.getContext("2d");

    if (trendChart) {

        trendChart.destroy();
    }

    trendChart =
        new Chart(ctx, {

            type: "line",

            data: {

                labels:
                    trend.map(
                        item => item.tahun
                    ),

                datasets: [

                    {
                        label: "PM2.5",

                        data:
                            trend.map(
                                item => item.pm25
                            ),

                        borderColor:
                            "#2563eb",

                        backgroundColor:
                            "rgba(37,99,235,.1)",

                        borderWidth: 3,

                        tension: 0.4,

                        fill: true,

                        yAxisID: "y"
                    },

                    {
                        label: "CO₂",

                        data:
                            trend.map(
                                item => item.co2
                            ),

                        borderColor:
                            "#22c55e",

                        backgroundColor:
                            "rgba(34,197,94,.1)",

                        borderWidth: 3,

                        tension: 0.4,

                        fill: false,

                        yAxisID: "y1"
                    }
                ]
            },

            options: {

                responsive: true,

                maintainAspectRatio: false,

                interaction: {

                    mode: "index",

                    intersect: false
                },

                plugins: {

                    legend: {

                        position: "top",

                        labels: {

                            padding: 20
                        }
                    }
                },

                scales: {

                    y: {

                        type: "linear",

                        position: "left",

                        title: {

                            display: true,

                            text: "PM2.5"
                        }
                    },

                    y1: {

                        type: "linear",

                        position: "right",

                        grid: {

                            drawOnChartArea: false
                        },

                        title: {

                            display: true,

                            text: "CO₂"
                        }
                    }
                }
            }
        });
}

// =====================================
// COMPARISON CHART
// =====================================

function buildComparisonChart(data) {

    const ctx =
        document
        .getElementById(
            "comparisonChart"
        )
        .getContext("2d");

    if (comparisonChart) {

        comparisonChart.destroy();
    }

    comparisonChart =
        new Chart(ctx, {

            type: "bar",

            data: {

                labels: [
                    "Urban",
                    "Non Urban"
                ],

                datasets: [

                    {
                        label: "PM2.5",

                        data: [
                            data.urban_pm25,
                            data.rural_pm25
                        ],

                        backgroundColor:
                            "#2563eb",

                        yAxisID: "y"
                    },

                    {
                        label: "CO₂",

                        data: [
                            data.urban_co2,
                            data.rural_co2
                        ],

                        backgroundColor:
                            "#94a3b8",

                        yAxisID: "y1"
                    }
                ]
            },

            options: {

                responsive: true,

                maintainAspectRatio: false,

                interaction: {

                    mode: "index",

                    intersect: false
                },

                scales: {

                    y: {

                        type: "linear",

                        position: "left",

                        title: {

                            display: true,

                            text: "PM2.5"
                        }
                    },

                    y1: {

                        type: "linear",

                        position: "right",

                        grid: {

                            drawOnChartArea: false
                        },

                        title: {

                            display: true,

                            text: "CO₂"
                        }
                    }
                }
            }
        });
}

// =====================================
// CORRELATION
// =====================================

function buildCorrelation(data) {

    const corr =
        data.correlation;

    let html = `

    <div class="recommendation-grid">

        <div class="recommend-card">

            <strong>

                Kendaraan ↔ Industri

            </strong>

            <br><br>

            ${corr.jumlah_kendaraan.jumlah_industri}

        </div>

        <div class="recommend-card">

            <strong>

                Kendaraan ↔ CO₂

            </strong>

            <br><br>

            ${corr.jumlah_kendaraan.co2}

        </div>

        <div class="recommend-card">

            <strong>

                Industri ↔ CO₂

            </strong>

            <br><br>

            ${corr.jumlah_industri.co2}

        </div>

        <div class="recommend-card">

            <strong>

                PM2.5 ↔ CO₂

            </strong>

            <br><br>

            ${corr.pm25.co2}

        </div>

    </div>

    `;

    document
        .getElementById(
            "correlationInsight"
        )
        .innerHTML = html;
}

// =====================================
// AI PREDICTION
// =====================================

async function predictEnvironment() {

    const payload = {

        jumlah_kendaraan:
            document.getElementById(
                "kendaraan"
            ).value,

        jumlah_industri:
            document.getElementById(
                "industri"
            ).value,

        suhu:
            document.getElementById(
                "suhu"
            ).value,

        kelembaban:
            document.getElementById(
                "kelembaban"
            ).value,

        pm25:
            document.getElementById(
                "pm25"
            ).value,

        co2:
            document.getElementById(
                "co2"
            ).value
    };

    try {

        const response =
            await fetch(
                "/api/predict",
                {

                    method: "POST",

                    headers: {

                        "Content-Type":
                        "application/json"
                    },

                    body:
                    JSON.stringify(
                        payload
                    )
                }
            );

        const data =
            await response.json();

        document.getElementById(
            "predictionResult"
        ).innerHTML =

        `
        🌍 Prediction Result:
        <strong>
            ${data.prediction}
        </strong>
        `;

    }

    catch (error) {

        console.error(error);
    }
}

// =====================================
// LOAD PROVINCES
// =====================================

async function loadProvinces() {

    try {

        const response =
            await fetch(
                "/api/provinces"
            );

        const data =
            await response.json();

        buildProvinceGrid(data);

    }

    catch(error){

        console.error(
            "Province Error:",
            error
        );
    }
}

// =====================================
// BUILD PROVINCE GRID
// =====================================

function buildProvinceGrid(
    provinces
){

    let html = "";

    provinces.forEach(
        province => {

            html += `

            <div class="risk-card">

                <h3>

                    ${province.provinsi}

                </h3>

                <p>
                    PM2.5 :
                    ${province.pm25}
                </p>

                <p>
                    CO₂ :
                    ${province.co2}
                </p>

                <p>
                    AEIS :
                    ${province.aeis_score}
                </p>

                <span
                    class="
                    risk-status
                    ${getStatusClass(
                        province.status
                    )}
                    "
                >

                    ${province.status}

                </span>

            </div>

            `;
        }
    );

    document
        .getElementById(
            "provinceGrid"
        )
        .innerHTML = html;
}

// =====================================
// AI CHAT
// =====================================

async function sendQuestion() {

    const input =
        document.getElementById(
            "userQuestion"
        );

    const question =
        input.value;

    if (!question) return;

    const chatBox =
        document.getElementById(
            "chatBox"
        );

    // USER MESSAGE

    chatBox.innerHTML += `

    <div class="user-message">

        ${question}

    </div>

    `;

    input.value = "";

    // LOADING

    chatBox.innerHTML += `

    <div
        class="ai-message"
        id="loadingMessage"
    >

        AI sedang berpikir...

    </div>

    `;

    chatBox.scrollTop =
        chatBox.scrollHeight;

    try {

        const response =
            await fetch(
                "/api/chat",
                {

                    method:"POST",

                    headers:{

                        "Content-Type":
                        "application/json"
                    },

                    body:JSON.stringify({

                        question:
                        question
                    })
                }
            );

        const data =
            await response.json();

        document
            .getElementById(
                "loadingMessage"
            )
            .remove();

        chatBox.innerHTML += `

        <div class="ai-message">

            ${formatAIResponse(data.response)}

        </div>

        `;

        chatBox.scrollTop =
            chatBox.scrollHeight;
    }

    catch(error){

        console.error(error);
    }
}

// =====================================
// FORMAT AI RESPONSE
// =====================================

function formatAIResponse(
    text
){

    return text

    .replace(/\n/g,"<br>")

    .replace(
        /•/g,
        "<br>•"
    );
}

// =====================================
// VEHICLE AND IND MONITORING
// =====================================

function buildVehicleMonitoring(
    vehicles
){

    let html = "";

    vehicles.forEach(
        item => {

            html += `

            <div class="vehicle-card">

                <div class="vehicle-header">

                    <h3>
                        ${item.wilayah}
                    </h3>

                    <span class="
                        vehicle-status
                        ${item.activity_status.toLowerCase()}
                    ">

                        ${item.activity_status}

                    </span>

                </div>

                <p class="vehicle-province">

                    ${item.provinsi}

                </p>

                <div class="vehicle-info">

                    <div class="vehicle-item">

                        <span>
                            Total Kendaraan
                        </span>

                        <strong>

                            ${Math.round(
                                item.jumlah_kendaraan
                            )}

                        </strong>

                    </div>

                    <div class="vehicle-item">

                        <span>
                            Total Industri
                        </span>

                        <strong>

                            ${Math.round(
                                item.jumlah_industri
                            )}

                        </strong>

                    </div>

                </div>

            </div>

            `;
        }
    );

    document.getElementById(
        "vehicleMonitoring"
    ).innerHTML = html;
}

// =====================================
// ACTIVE NAVBAR
// =====================================

const sections =
document.querySelectorAll("section");

const navLinks =
document.querySelectorAll(
    ".nav-menu a"
);

window.addEventListener(
    "scroll",
    () => {

        let current = "";

        sections.forEach(
            section => {

                const sectionTop =
                    section.offsetTop;

                if(
                    pageYOffset >=
                    sectionTop - 200
                ){

                    current =
                    section.getAttribute(
                        "id"
                    );
                }
            }
        );

        navLinks.forEach(
            link => {

                link.classList.remove(
                    "active-nav"
                );

                if(
                    link.href.includes(
                        current
                    )
                ){

                    link.classList.add(
                        "active-nav"
                    );
                }
            }
        );
    }
);

// =====================================
// INIT
// =====================================

loadEnvironment();

loadInsight();

loadProvinces();