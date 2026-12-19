window.onload = function () {
  $("#dashboard-filter-form").submit(function () {
    const params = {};
    const name = ($("#filter-name").val() || "").trim();
    const status = ($("#filter-status").val() || "").trim();
    const gender = ($("#filter-gender").val() || "").trim();
    const jambScore = ($("#filter-jamb").val() || "").trim();
    if (name !== "") params.name = name;
    if (status !== "") params.status = status;
    if (gender !== "") params.gender = gender;
    if (jambScore !== "") params.jamb_score = jambScore;

    $("#filter-status-msg").text("Searching...");
    $.ajax({
      url: "/api/filter-students", // replace with your actual Python route URL
      method: "GET",
      data: params,
      dataType: "json",
      contentType: "application/json, charset=UTF-8",
      success: function (response) {
        console.log(
          "Filtered results:",
          response.results || response.items || [],
        );
        $("#filter-status-msg").text("");

        renderResults(response.results || response.items || []);
      },
      error: function () {
        console.error("Error filtering records.");
        $("#filter-status-msg").text(
          "Error filtering records. Please try again.",
        );
      },
    });
  });
  function escapeHtml(value) {
    return String(value ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function renderResults(rows) {
    const $tbody = $("#students-tbody");
    $tbody.empty();

    if (!Array.isArray(rows) || rows.length === 0) {
      $tbody.append(`
      <tr>
        <td colspan="6" class="empty-row">No student records found.</td>
      </tr>
    `);
      return;
    }

    rows.forEach((record, index) => {
      const fullName = [record.first_name, record.middle_name, record.last_name]
        .filter(
          (part) =>
            part !== null && part !== undefined && String(part).trim() !== "",
        )
        .join(" ");

      const recordId = escapeHtml(record.id);

      const rowHtml = `
      <tr>
        <td>${index + 1}</td>
        <td>${escapeHtml(fullName)}</td>
        <td>${escapeHtml(record.gender)}</td>
        <td>${escapeHtml(record.jamb_score)}</td>
        <td>${escapeHtml(record.admission_status ?? "")}</td>
        <td>
          <button type="button" class="row-action-btn" aria-label="View Record id=${recordId}">View</button>
        </td>
      </tr>
    `;

      $tbody.append(rowHtml);
    });
  }
  $(document).on("click", ".view-row-action-btn", function () {
    const studentId = $(this).data("student-id");
    if (!studentId) return;

    window.location.href = `/student/${studentId}`;
  });
};
