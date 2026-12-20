const heightInput = document.getElementById("height");
const weightInput = document.getElementById("weight");
const bmiResult = document.getElementById("bmiResult");
const riskForm = document.getElementById("riskForm");

function calculateBMI() {
    const height = Number(heightInput.value);
    const weight = Number(weightInput.value);

    if (height > 0 && weight > 0) {
        const bmi = weight / ((height / 100) ** 2);
        bmiResult.textContent = `Your calculated BMI: ${bmi.toFixed(1)}`;
    } else {
        bmiResult.textContent = "Your BMI will appear here.";
    }
}

heightInput.addEventListener("input", calculateBMI);
weightInput.addEventListener("input", calculateBMI);

function numberOrNull(id) {
    const value = document.getElementById(id).value.trim();
    return value === "" ? null : Number(value);
}

function selectOrNull(id) {
    const value = document.getElementById(id).value;
    return value === "" ? null : Number(value);
}

riskForm.addEventListener("submit", (event) => {
    event.preventDefault();

    const height = numberOrNull("height");
    const weight = numberOrNull("weight");

    const bmi = height && weight
        ? weight / ((height / 100) ** 2)
        : null;

    const sexValue = document.getElementById("sex").value;

    if (!["male", "female"].includes(sexValue)) {
        alert("Please select male or female for this research model.");
        return;
    }

    const payload = {
        age: numberOrNull("age"),
        sex: sexValue,
        bmi,
        ethanol: numberOrNull("ethanol"),
        fatty_liver: selectOrNull("fatty_liver"),
        exercise: selectOrNull("exercise"),
        alt: numberOrNull("alt"),
        ast: numberOrNull("ast"),
        ggt: numberOrNull("ggt"),
        hdl: numberOrNull("hdl"),
        total_cholesterol: numberOrNull("total_cholesterol"),
        triglycerides: numberOrNull("triglycerides"),
        hba1c: numberOrNull("hba1c"),
        smoking: selectOrNull("smoking"),
        fasting_glucose: numberOrNull("glucose"),
        systolic_bp: numberOrNull("bp"),
        diastolic_bp: numberOrNull("diastolic_bp"),
        horizon_years: Number(document.getElementById("horizon").value)
    };

    sessionStorage.setItem("diabetesPayload", JSON.stringify(payload));

    window.location.href = "/processing";
});