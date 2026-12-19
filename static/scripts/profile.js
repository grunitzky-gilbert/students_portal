$(function () {
  const $layout = $(".profile-layout");
  const studentId = $layout.data("student-id");
  const $select = $("#change-status");
  const $badge = $("#status-badge");
  const $statusText = $("#status-text");
  const $feedback = $("#feedback-msg");

  $select.on("change", function () {
    const newStatus = $(this).val();
    if (!newStatus) return;

    $select.prop("disabled", true);
    $feedback.removeClass("error").text("Saving status...");

    $.ajax({
      url: `/api/students/${studentId}/status`,
      method: "POST",
      contentType: "application/json",
      data: JSON.stringify({ status: newStatus }),
    })
      .done(function (res) {
        $badge.text(res.status);
        $statusText.text(res.status);
        $feedback.removeClass("error").text(`Status updated to "${res.status}".`);
      })
      .fail(function (xhr) {
        const msg = xhr.responseJSON?.error || "Could not update status.";
        $feedback.addClass("error").text(msg);
      })
      .always(function () {
        $select.prop("disabled", false);
      });
  });
});
