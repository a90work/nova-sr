const startButton = document.getElementById("startButton");
const hero = document.getElementById("hero");
const formCard = document.getElementById("formCard");
const form = document.getElementById("questionForm");

const steps = Array.from(
    document.querySelectorAll(".step")
);

const progressBar =
    document.getElementById("progressBar");

const progressText =
    document.getElementById("progressText");

let currentStep = 0;


function showStep(index) {

    currentStep = index;

    steps.forEach((step, i) => {

        step.classList.toggle(
            "active",
            i === currentStep
        );

    });

    const percentage =
        ((currentStep + 1) / steps.length) * 100;

    progressBar.style.width =
        `${percentage}%`;

    progressText.textContent =
        `مرحله ${currentStep + 1} از ${steps.length}`;

    window.scrollTo({
        top: 0,
        behavior: "smooth"
    });
}


function validateCurrentStep() {

    const step = steps[currentStep];

    const fields = Array.from(
        step.querySelectorAll(
            "input:not([type='radio']), textarea"
        )
    );

    for (const field of fields) {

        if (!field.checkValidity()) {

            field.reportValidity();

            return false;
        }
    }


    const radioButtons = Array.from(
        step.querySelectorAll(
            "input[type='radio'][required]"
        )
    );


    if (radioButtons.length > 0) {

        const groups = [
            ...new Set(
                radioButtons.map(
                    radio => radio.name
                )
            )
        ];


        for (const group of groups) {

            const selected =
                step.querySelector(
                    `input[name="${group}"]:checked`
                );

            if (!selected) {

                alert(
                    "یکی از گزینه‌ها رو انتخاب کن 😊"
                );

                return false;
            }
        }
    }


    return true;
}


/* START */

startButton.addEventListener(
    "click",
    () => {

        hero.classList.add("hide");

        setTimeout(() => {

            hero.style.display = "none";

            formCard.classList.remove(
                "hidden"
            );

            showStep(0);

        }, 250);
    }
);


/* NEXT */

document
    .querySelectorAll(".next-button")
    .forEach(button => {

        button.addEventListener(
            "click",
            () => {

                if (!validateCurrentStep()) {
                    return;
                }

                if (
                    currentStep <
                    steps.length - 1
                ) {

                    showStep(
                        currentStep + 1
                    );
                }
            }
        );
    });


/* PREVIOUS */

document
    .querySelectorAll(".prev-button")
    .forEach(button => {

        button.addEventListener(
            "click",
            () => {

                if (currentStep > 0) {

                    showStep(
                        currentStep - 1
                    );
                }
            }
        );
    });


/* SUBMIT */

form.addEventListener(
    "submit",
    event => {

        if (!validateCurrentStep()) {

            event.preventDefault();
        }
    }
);