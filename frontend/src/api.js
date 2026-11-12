const API_URL = "http://127.0.0.1:8000";

// Shared response handler
async function handleResponse(response, fallbackMessage) {
  const data = await response.json().catch(() => ({}));

  if (!response.ok) {
    throw new Error(data.detail || fallbackMessage);
  }

  return data;
}

// REGISTER
export async function registerStudent(studentData) {
  const response = await fetch(`${API_URL}/students`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(studentData),
  });

  return handleResponse(response, "Registration failed");
}

// LOGIN
export async function loginStudent(email, password) {
  const response = await fetch(`${API_URL}/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password }),
  });

  return handleResponse(response, "Login failed");
}

// DASHBOARD
export async function getDashboard(studentId) {
  const response = await fetch(`${API_URL}/agents/dashboard/${studentId}`);
  return handleResponse(response, "Failed to load dashboard");
}

// GET STUDENT PROFILE AND ALL SAVED RECORDS
export async function getStudentData(studentId) {
  const response = await fetch(`${API_URL}/students/${studentId}/data`);
  return handleResponse(response, "Failed to fetch student records");
}

// UPDATE STUDENT PROFILE
export async function updateStudent(studentId, studentData) {
  const response = await fetch(`${API_URL}/students/${studentId}`, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(studentData),
  });

  return handleResponse(response, "Profile update failed");
}

// Shared helper for creating records
async function postRecord(endpoint, payload, message) {
  const response = await fetch(`${API_URL}/${endpoint}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });

  return handleResponse(response, message);
}

// ADD SUBJECT
export async function addSubject(subjectData) {
  return postRecord("subjects", subjectData, "Failed to add subject");
}

// ADD SKILL
export async function addSkill(skillData) {
  return postRecord("skills", skillData, "Failed to add skill");
}

// ADD PROJECT
export async function addProject(projectData) {
  return postRecord("projects", projectData, "Failed to add project");
}

// ADD CERTIFICATION
export async function addCertification(certificationData) {
  return postRecord(
    "certifications",
    certificationData,
    "Failed to add certification"
  );
}

// ADD TASK
export async function addTask(taskData) {
  return postRecord("tasks", taskData, "Failed to add task");
}
// UPDATE SAVED RECORD
export async function updateRecord(
  recordType,
  recordId,
  studentId,
  recordData
) {
  const response = await fetch(
    `${API_URL}/records/${recordType}/${recordId}?student_id=${studentId}`,
    {
      method: "PUT",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(recordData),
    }
  );

  return handleResponse(response, "Failed to update record");
}

// DELETE SAVED RECORD
export async function deleteRecord(
  recordType,
  recordId,
  studentId
) {
  const response = await fetch(
    `${API_URL}/records/${recordType}/${recordId}?student_id=${studentId}`,
    {
      method: "DELETE",
    }
  );

  return handleResponse(response, "Failed to delete record");
}
// ACADEMIC ML PREDICTION
export async function predictAcademicPerformance(inputData) {
  const response = await fetch(
    `${API_URL}/ml/predict-academic-performance`,
    {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(inputData),
    }
  );

  return handleResponse(
    response,
    "Academic prediction failed"
  );
}
// SAVE ACADEMIC PREDICTION
export async function savePredictionHistory(studentId, predictionData) {
  const response = await fetch(
    `${API_URL}/ml/prediction-history/${studentId}`,
    {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(predictionData),
    }
  );

  return handleResponse(response, "Failed to save prediction");
}

// GET ACADEMIC PREDICTION HISTORY
export async function getPredictionHistory(studentId) {
  const response = await fetch(
    `${API_URL}/ml/prediction-history/${studentId}`
  );

  return handleResponse(response, "Failed to load prediction history");
}