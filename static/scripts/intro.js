document.addEventListener("DOMContentLoaded", () => {
  const previewText = document.getElementById("ai-preview-text");
  const tabButtons = document.querySelectorAll(".tab-btn");

  const modeDescriptions = {
    tutor:
      '"Your AI tutor breaks down IT concepts, answers questions on demand, and keeps you moving through each course module."',
    quizzes:
      '"Targeted quizzes test your understanding after every lesson so you build real retention before moving forward."',
    grading:
      '"Submissions are evaluated and graded systematically with clear feedback so you always know where you stand."',
  };

  tabButtons.forEach((btn) => {
    btn.addEventListener("click", () => {
      const mode = btn.dataset.mode;
      if (!mode || !modeDescriptions[mode]) return;

      tabButtons.forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");

      if (previewText) {
        previewText.textContent = modeDescriptions[mode];
      }
    });
  });
});