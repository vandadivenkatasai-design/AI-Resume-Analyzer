document.addEventListener("DOMContentLoaded", function () {

    const form = document.querySelector("form");
    const resume = document.getElementById("resume");
    const button = document.getElementById("analyzeBtn");

    resume.addEventListener("change", function () {

        const file = resume.files[0];

        if (file) {

            if (!file.name.toLowerCase().endsWith(".pdf")) {
                alert("Please upload a PDF file.");
                resume.value = "";
                return;
            }

            if (file.size > 5 * 1024 * 1024) {
                alert("File size must be below 5 MB.");
                resume.value = "";
            }
        }
    });

    form.addEventListener("submit", function () {
        button.innerText = "Analyzing Resume...";
        button.disabled = true;
    });

    const results = document.querySelector(".results");

    if (results) {
        results.scrollIntoView({
            behavior: "smooth"
        });
    }

    window.addEventListener("pageshow", function () {
        button.disabled = false;
        button.innerText = "Analyze Resume";
    });

});