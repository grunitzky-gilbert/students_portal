document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("registration-form");
  const notification = document.getElementById("form-notification");
  const submitBtn = document.getElementById("submit-btn");
  const stateSelect = document.getElementById("state_of_origin");
  const lgaSelect = document.getElementById("local_government");

  function showError(message) {
    notification.textContent = message;
    notification.className = "portal-alert error";
    notification.scrollIntoView({ behavior: "smooth", block: "nearest" });
  }

  function clearError() {
    notification.textContent = "";
    notification.className = "portal-alert hidden";
  }

  function validateForm() {
    const imageInput = document.getElementById("profile_image");
    const firstName = document.getElementById("first_name").value.trim();
    const middleName = document.getElementById("middle_name").value.trim();
    const lastName = document.getElementById("last_name").value.trim();
    const email = document.getElementById("email").value.trim();
    const dob = document.getElementById("dob").value.trim();
    const genderEl = document.querySelector('input[name="gender"]:checked');
    const phone = document.getElementById("phone_number").value.trim();
    const address = document.getElementById("address").value.trim();
    const stateVal = stateSelect.value.trim();
    const lgaVal = lgaSelect.value.trim();
    const nextOfKin = document.getElementById("next_of_kin").value.trim();
    const jambScore = document.getElementById("jamb_score").value.trim();

    if (!imageInput.files || imageInput.files.length === 0) {
      showError("Please choose an image file before submitting.");
      return false;
    }

    if (
      !firstName ||
      !middleName ||
      !lastName ||
      !email ||
      !dob ||
      !genderEl ||
      !phone ||
      !address ||
      !stateVal ||
      !lgaVal ||
      !nextOfKin ||
      !jambScore
    ) {
      showError("Please fill in all required fields before submitting.");
      return false;
    }

    if (phone.length < 10) {
      showError("Please enter a valid phone number.");
      return false;
    }

    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
      showError("Please enter a valid email address.");
      return false;
    }

    if (Number.isNaN(Number(jambScore)) || Number(jambScore) < 0) {
      showError("Please enter a valid number for Jamb Score.");
      return false;
    }

    return true;
  }

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    clearError();

    if (!validateForm()) {
      return;
    }

    const formData = new FormData(form);
    submitBtn.disabled = true;
    submitBtn.textContent = "Submitting...";

    try {
      const response = await fetch("/api/submit-student", {
        method: "POST",
        body: formData,
      });

      const result = await response.json();
      if (response.ok && result.success) {
        console.log("Registration details saved successfully.");
        window.location.href = "/dashboard";
      } else {
        showError(result.message || "Failed to save registration details.");
        submitBtn.disabled = false;
        submitBtn.textContent = "Submit";
      }
    } catch (error) {
      showError(
        "Could not save details. Please check your connection and try again.",
      );
      submitBtn.disabled = false;
      submitBtn.textContent = "Submit";
    }
  });
});
