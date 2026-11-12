
import { useCallback, useEffect, useState } from "react";
import AcademicPrediction from "./AcademicPrediction";

import {
  getDashboard,
  getStudentData,
  updateStudent,
  addSubject,
  addSkill,
  addProject,
  addCertification,
  addTask,
  updateRecord,
  deleteRecord,
} from "./api";

import "./Dashboard.css";
import "./StudyPlanner.css";

// EMPTY DATA ENTRY FORM
const emptyEntryForm = {
  subject_name: "",
  marks: "",
  attendance: "",
  skill_name: "",
  skill_level: "Beginner",
  project_name: "",
  technology: "",
  status: "In Progress",
  description: "",
  certification_name: "",
  provider: "",
  completion_date: "",
  task_name: "",
  category: "Academic",
  deadline: "",
  priority: "Medium",
};

// FIELDS AVAILABLE FOR EDITING
const editFields = {
  subjects: [
    { name: "subject_name", label: "Subject Name" },
    { name: "marks", label: "Marks", type: "number" },
    { name: "attendance", label: "Attendance (%)", type: "number" },
  ],

  skills: [
    { name: "skill_name", label: "Skill Name" },
    {
      name: "skill_level",
      label: "Skill Level",
      options: ["Beginner", "Intermediate", "Advanced"],
    },
  ],

  projects: [
    { name: "project_name", label: "Project Name" },
    { name: "technology", label: "Technologies" },
    {
      name: "status",
      label: "Status",
      options: ["Planned", "In Progress", "Completed"],
    },
    { name: "description", label: "Description" },
  ],

  certifications: [
    { name: "certification_name", label: "Certification Name" },
    { name: "provider", label: "Provider" },
    {
      name: "status",
      label: "Status",
      options: ["Planned", "In Progress", "Completed"],
    },
    {
      name: "completion_date",
      label: "Completion Date",
      type: "date",
    },
  ],

  tasks: [
    { name: "task_name", label: "Task Name" },
    {
      name: "category",
      label: "Category",
      options: ["Academic", "Project", "Career", "Personal"],
    },
    { name: "deadline", label: "Deadline", type: "date" },
    {
      name: "priority",
      label: "Priority",
      options: ["High", "Medium", "Low"],
    },
    {
      name: "status",
      label: "Status",
      options: ["Pending", "In Progress", "Completed"],
    },
  ],
};

function Dashboard({ studentId, onLogout }) {
  const [dashboard, setDashboard] = useState(null);

  const [studentData, setStudentData] = useState({
    subjects: [],
    skills: [],
    projects: [],
    certifications: [],
    tasks: [],
  });

  const [loading, setLoading] = useState(true);
  const [recordsLoading, setRecordsLoading] = useState(false);

  const [activeSection, setActiveSection] = useState("overview");
  const [dataType, setDataType] = useState("subject");

  const [formMessage, setFormMessage] = useState("");
  const [formError, setFormError] = useState("");

  const [saving, setSaving] = useState(false);
  const [editSaving, setEditSaving] = useState(false);

  const [editingRecord, setEditingRecord] = useState(null);
  const [editForm, setEditForm] = useState({});

  const [profileForm, setProfileForm] = useState({
    name: "",
    branch: "",
    semester: "",
    cgpa: "",
    career_goal: "",
  });

  const [entryForm, setEntryForm] = useState(emptyEntryForm);

  // LOAD DASHBOARD
  const loadDashboard = useCallback(async () => {
    try {
      setLoading(true);

      const data = await getDashboard(studentId);

      setDashboard(data);

      const profile = data.student_profile || {};

      setProfileForm({
        name: profile.name || "",
        branch: profile.branch || "",
        semester: profile.semester ?? "",
        cgpa: profile.cgpa ?? "",
        career_goal: profile.career_goal || "",
      });
    } catch (error) {
      setFormError(error.message);
    } finally {
      setLoading(false);
    }
  }, [studentId]);

  // LOAD SAVED RECORDS
  const loadStudentData = useCallback(async () => {
    try {
      setRecordsLoading(true);

      const data = await getStudentData(studentId);

      setStudentData({
        subjects: data.subjects || [],
        skills: data.skills || [],
        projects: data.projects || [],
        certifications: data.certifications || [],
        tasks: data.tasks || [],
      });
    } catch (error) {
      setFormError(error.message);
    } finally {
      setRecordsLoading(false);
    }
  }, [studentId]);

  // INITIAL LOAD
  useEffect(() => {
    loadDashboard();
    loadStudentData();
  }, [loadDashboard, loadStudentData]);

  // REFRESH ALL DATA
  const refreshAllData = async () => {
    await Promise.all([
      loadDashboard(),
      loadStudentData(),
    ]);
  };

  // UPDATE PROFILE
  const handleProfileSave = async (event) => {
    event.preventDefault();

    try {
      setSaving(true);
      setFormMessage("");
      setFormError("");

      const payload = {
        name: profileForm.name.trim(),
        branch: profileForm.branch.trim(),
        semester:
          profileForm.semester === ""
            ? null
            : Number(profileForm.semester),
        cgpa:
          profileForm.cgpa === ""
            ? null
            : Number(profileForm.cgpa),
        career_goal: profileForm.career_goal,
      };

      await updateStudent(studentId, payload);

      setFormMessage("Student profile updated successfully.");

      await refreshAllData();
    } catch (error) {
      setFormError(error.message);
    } finally {
      setSaving(false);
    }
  };

  // ADD NEW INFORMATION
  const handleEntrySave = async (event) => {
    event.preventDefault();

    try {
      setSaving(true);
      setFormMessage("");
      setFormError("");

      const id = Number(studentId);

      if (dataType === "subject") {
        await addSubject({
          student_id: id,
          subject_name: entryForm.subject_name.trim(),
          marks:
            entryForm.marks === ""
              ? null
              : Number(entryForm.marks),
          attendance:
            entryForm.attendance === ""
              ? null
              : Number(entryForm.attendance),
        });
      } else if (dataType === "skill") {
        await addSkill({
          student_id: id,
          skill_name: entryForm.skill_name.trim(),
          skill_level: entryForm.skill_level,
        });
      } else if (dataType === "project") {
        await addProject({
          student_id: id,
          project_name: entryForm.project_name.trim(),
          technology: entryForm.technology.trim(),
          status: entryForm.status,
          description: entryForm.description.trim(),
        });
      } else if (dataType === "certification") {
        await addCertification({
          student_id: id,
          certification_name:
            entryForm.certification_name.trim(),
          provider: entryForm.provider.trim(),
          status: entryForm.status,
          completion_date: entryForm.completion_date,
        });
      } else if (dataType === "task") {
        await addTask({
          student_id: id,
          task_name: entryForm.task_name.trim(),
          category: entryForm.category,
          deadline: entryForm.deadline,
          priority: entryForm.priority,
          status: "Pending",
        });
      }

      setFormMessage("Information saved successfully!");

      setEntryForm({ ...emptyEntryForm });

      await refreshAllData();
    } catch (error) {
      setFormError(error.message);
    } finally {
      setSaving(false);
    }
  };

  // OPEN EDIT FORM
  const handleEditClick = (recordType, item) => {
    const idFields = {
      subjects: "subject_id",
      skills: "skill_id",
      projects: "project_id",
      certifications: "certification_id",
      tasks: "task_id",
    };

    setEditingRecord({
      type: recordType,
      id: item[idFields[recordType]],
    });

    const values = {};

    editFields[recordType].forEach((field) => {
      values[field.name] = item[field.name] ?? "";
    });

    setEditForm(values);

    setFormMessage("");
    setFormError("");
  };

  // SAVE EDITED RECORD
  const handleEditSave = async (event) => {
    event.preventDefault();

    if (!editingRecord) return;

    try {
      setEditSaving(true);
      setFormError("");
      setFormMessage("");

      const payload = {};

      editFields[editingRecord.type].forEach((field) => {
        const value = editForm[field.name];

        payload[field.name] =
          field.type === "number"
            ? value === "" ? null : Number(value)
            : value;
      });

      await updateRecord(
        editingRecord.type,
        editingRecord.id,
        studentId,
        payload
      );

      setEditingRecord(null);
      setEditForm({});

      await refreshAllData();

      setFormMessage("Record updated successfully!");
    } catch (error) {
      setFormError(error.message);
    } finally {
      setEditSaving(false);
    }
  };

  // CANCEL EDITING
  const handleEditCancel = () => {
    setEditingRecord(null);
    setEditForm({});
  };

  // DELETE RECORD
  const handleDeleteClick = async (recordType, recordId) => {
    const confirmed = window.confirm(
      "Are you sure you want to delete this record?"
    );

    if (!confirmed) return;

    try {
      setFormError("");
      setFormMessage("");

      await deleteRecord(recordType, recordId, studentId);

      if (
        editingRecord?.type === recordType &&
        editingRecord?.id === recordId
      ) {
        handleEditCancel();
      }

      await refreshAllData();

      setFormMessage("Record deleted successfully!");
    } catch (error) {
      setFormError(error.message);
    }
  };

  // REUSABLE SAVED RECORD DISPLAY
  const renderRecordGroup = (
    title,
    records,
    idField,
    recordType,
    renderContent,
    emptyText
  ) => (
    <div className="twin-record-group">
      <h4>
        {title} ({records.length})
      </h4>

      {records.length ? (
        records.map((item) => {
          const recordId = item[idField];

          const isEditing =
            editingRecord?.type === recordType &&
            editingRecord?.id === recordId;

          return (
            <div
              className="twin-record-item"
              key={recordId}
            >
              <div className="twin-record-content">
                {renderContent(item)}
              </div>

              <span className="twin-record-id">
                ID: {recordId}
              </span>

              <div className="twin-record-actions">
                <button
                  type="button"
                  onClick={() =>
                    handleEditClick(recordType, item)
                  }
                  disabled={editSaving}
                >
                  Edit
                </button>

                <button
                  type="button"
                  className="twin-delete-button"
                  onClick={() =>
                    handleDeleteClick(recordType, recordId)
                  }
                >
                  Delete
                </button>
              </div>

              {isEditing && (
                <form
                  className="twin-edit-form"
                  onSubmit={handleEditSave}
                >
                  <h4>Edit {title}</h4>

                  {editFields[recordType].map((field) => (
                    <div key={field.name}>
                      <label>{field.label}</label>

                      {field.options ? (
                        <select
                          value={editForm[field.name] ?? ""}
                          onChange={(e) =>
                            setEditForm({
                              ...editForm,
                              [field.name]: e.target.value,
                            })
                          }
                        >
                          {field.options.map((option) => (
                            <option
                              key={option}
                              value={option}
                            >
                              {option}
                            </option>
                          ))}
                        </select>
                      ) : field.name === "description" ? (
                        <textarea
                          rows="3"
                          value={editForm[field.name] ?? ""}
                          onChange={(e) =>
                            setEditForm({
                              ...editForm,
                              [field.name]: e.target.value,
                            })
                          }
                        />
                      ) : (
                        <input
                          type={field.type || "text"}
                          value={editForm[field.name] ?? ""}
                          min={
                            field.type === "number"
                              ? 0
                              : undefined
                          }
                          max={
                            field.name === "marks" ||
                            field.name === "attendance"
                              ? 100
                              : undefined
                          }
                          onChange={(e) =>
                            setEditForm({
                              ...editForm,
                              [field.name]: e.target.value,
                            })
                          }
                        />
                      )}
                    </div>
                  ))}

                  <button
                    type="submit"
                    disabled={editSaving}
                  >
                    {editSaving
                      ? "Updating..."
                      : "Save Changes"}
                  </button>

                  <button
                    type="button"
                    onClick={handleEditCancel}
                    disabled={editSaving}
                  >
                    Cancel
                  </button>
                </form>
              )}
            </div>
          );
        })
      ) : (
        <p className="twin-record-empty">
          {emptyText}
        </p>
      )}
    </div>
  );

  // LOADING SCREEN
  if (loading) {
    return (
      <div className="twin-loading">
        <div className="twin-spinner" />
        <h2>Building your Academic Twin...</h2>
        <p>Your agents are analyzing your profile.</p>
      </div>
    );
  }

  // ERROR SCREEN
  if (!dashboard) {
    return (
      <div className="twin-error">
        <h2>Unable to load dashboard</h2>
        {formError && <p>{formError}</p>}
        <button onClick={loadDashboard}>Try Again</button>
      </div>
    );
  }

  // DASHBOARD DATA
  const profile = dashboard.student_profile || {};
  const agents = dashboard.agent_results || {};
  const today = dashboard.what_should_i_do_today || {};

  const academic = agents.academic || {};
  const career = agents.career || {};
  const progress = agents.progress || {};

  // Study Planner Agent results (supports both backend key names).
  const studyPlan = agents.study_plan || agents.study_planner || {};

  const projects = agents.projects || agents.project || {};

  const opportunities =
    agents.opportunities || agents.opportunity || {};

  const actions = today.actions || [];

  const currentSkills = career.current_skills || [];

  // Prepare saved subject records for the academic charts.
  const subjectChartData = (studentData.subjects || [])
    .map((subject) => {
      const marksValue =
        subject.marks === null || subject.marks === undefined || subject.marks === ""
          ? null
          : Number(subject.marks);
      const attendanceValue =
        subject.attendance === null ||
        subject.attendance === undefined ||
        subject.attendance === ""
          ? null
          : Number(subject.attendance);

      return {
        name: subject.subject_name || "Unnamed subject",
        marks: Number.isFinite(marksValue) ? marksValue : null,
        attendance: Number.isFinite(attendanceValue) ? attendanceValue : null,
      };
    })
    .filter((subject) => subject.marks !== null || subject.attendance !== null);

  const missingSkills =
    career.missing_technical_skills ||
    career.missing_skills ||
    [];

  return (
    <div className="twin-dashboard">

      {/* HEADER */}
      <header className="twin-header">
        <div className="twin-brand">
          <div className="twin-brand-icon">SA</div>

          <div>
            <h1>Smart Academic Twin</h1>
            <span>
              Personalized Academic &amp; Career Planner
            </span>
          </div>
        </div>

        <div className="twin-header-right">
          <div className="twin-status">
            <span className="twin-status-dot" />
            Twin Active
          </div>

          <button
            className="twin-logout"
            onClick={onLogout}
          >
            Logout
          </button>
        </div>
      </header>

      {/* NAVIGATION */}
      <nav className="twin-nav">
        {[
          ["overview", "Overview"],
          ["academic", "Academic"],
          ["prediction", "Academic Prediction"],
          ["study", "Study Planner"],
          ["career", "Career"],
          ["projects", "Projects"],
          ["opportunities", "Opportunities"],
          ["data", "Data Entry"],
        ].map(([value, label]) => (
          <button
            key={value}
            className={
              activeSection === value ? "active" : ""
            }
            onClick={() => {
              setActiveSection(value);
              setFormMessage("");
              setFormError("");

              if (value === "data") {
                loadStudentData();
              }
            }}
          >
            {label}
          </button>
        ))}
      </nav>

      <main className="twin-main">

        {/* WELCOME */}
        <section className="twin-welcome">
          <div>
            <p className="twin-eyebrow">
              YOUR ACADEMIC TWIN
            </p>

            <h2>
              Welcome back,{" "}
              {profile.name || dashboard.student_name}
            </h2>

            <p>
              Your personalized academic and career insights are ready.
            </p>
          </div>

          <div className="twin-goal">
            <span>Current Career Goal</span>
            <strong>
              {profile.career_goal || "Not specified"}
            </strong>
          </div>
        </section>

        {/* ACADEMIC PREDICTION */}
        {activeSection === "prediction" && (
          <section className="twin-detail-section">
            <AcademicPrediction studentId={studentId} />
          </section>
        )}

        {/* OVERVIEW */}
        {activeSection === "overview" && (
          <>
            <section className="twin-stats">

              <div className="twin-stat-card">
                <span className="twin-stat-label">CGPA</span>
                <strong>{profile.cgpa ?? "—"}</strong>
                <small>
                  Semester {profile.semester || "—"}
                </small>
              </div>

              <div className="twin-stat-card">
                <span className="twin-stat-label">Subjects</span>
                <strong>
                  {progress.academic_progress?.total_subjects
                    ?? studentData.subjects.length}
                </strong>
                <small>
                  {academic.weak_subjects?.length || 0}
                  {" "}need attention
                </small>
              </div>

              <div className="twin-stat-card">
                <span className="twin-stat-label">Projects</span>
                <strong>
                  {progress.project_progress?.total_projects
                    ?? studentData.projects.length}
                </strong>
                <small>
                  {progress.project_progress?.completed_projects?.length || 0}
                  {" "}completed
                </small>
              </div>

              <div className="twin-stat-card">
                <span className="twin-stat-label">Skills</span>
                <strong>
                  {currentSkills.length || studentData.skills.length}
                </strong>
                <small>
                  {missingSkills.length} skill gaps
                </small>
              </div>

            </section>

            {/* DAILY ACTIONS */}
            <section className="twin-section">
              <div className="twin-section-heading">
                <div>
                  <p className="twin-eyebrow">
                    DAILY DECISION ENGINE
                  </p>
                  <h3>What should I do today?</h3>
                </div>

                <span className="twin-action-count">
                  {actions.length} actions
                </span>
              </div>

              <div className="twin-actions">
                {actions.length === 0 ? (
                  <div className="twin-empty">
                    No actions available right now.
                  </div>
                ) : (
                  actions.map((item, index) => (
                    <div
                      className="twin-action"
                      key={index}
                    >
                      <div className="twin-action-number">
                        {String(index + 1).padStart(2, "0")}
                      </div>

                      <div className="twin-action-content">
                        <div className="twin-action-top">
                          <h4>{item.action}</h4>

                          <span
                            className={`twin-priority ${String(
                              item.priority || "Medium"
                            ).toLowerCase()}`}
                          >
                            {item.priority || "Medium"}
                          </span>
                        </div>

                        <p>{item.reason}</p>

                        <span className="twin-category">
                          {item.category}
                        </span>
                      </div>
                    </div>
                  ))
                )}
              </div>
            </section>

            {/* ACADEMIC AND PROGRESS */}
            <section className="twin-grid">

              <div className="twin-panel">
                <div className="twin-panel-heading">
                  <div>
                    <p className="twin-eyebrow">
                      ACADEMIC AGENT
                    </p>
                    <h3>Academic Overview</h3>
                  </div>
                </div>

                {academic.weak_subjects?.length ? (
                  <div className="twin-list">
                    {academic.weak_subjects.map(
                      (subject, index) => (
                        <div
                          className="twin-list-item"
                          key={index}
                        >
                          <div>
                            <strong>{subject.subject}</strong>
                            <span>Needs improvement</span>
                          </div>
                          <b>{subject.marks}</b>
                        </div>
                      )
                    )}
                  </div>
                ) : (
                  <div className="twin-positive">
                    Academic performance is currently satisfactory.
                  </div>
                )}
              </div>

              <div className="twin-panel">
                <div className="twin-panel-heading">
                  <div>
                    <p className="twin-eyebrow">
                      PROGRESS CRITIC
                    </p>
                    <h3>Current Progress</h3>
                  </div>

                  <span className="twin-progress-status">
                    {progress.overall_status || "On Track"}
                  </span>
                </div>

                <div className="twin-progress-items">
                  <div>
                    <span>Tasks</span>
                    <strong>
                      {progress.task_progress?.completed_tasks || 0}
                      {" / "}
                      {progress.task_progress?.total_tasks || 0}
                    </strong>
                  </div>

                  <div>
                    <span>Projects</span>
                    <strong>
                      {progress.project_progress?.completed_projects?.length || 0}
                      {" / "}
                      {progress.project_progress?.total_projects || 0}
                    </strong>
                  </div>

                  <div>
                    <span>Certifications</span>
                    <strong>
                      {progress.certification_progress?.completed_certifications?.length || 0}
                      {" / "}
                      {progress.certification_progress?.total_certifications || 0}
                    </strong>
                  </div>
                </div>
              </div>

            </section>
          </>
        )}

        {/* ACADEMIC */}
        {activeSection === "academic" && (
          <section className="twin-detail-section">
            <p className="twin-eyebrow">ACADEMIC AGENT</p>
            <h2>Academic Performance</h2>

            {/* ACADEMIC PERFORMANCE SUMMARY */}
            <div className="twin-academic-summary">
              <div className="twin-academic-summary-header">
                <h3>Academic Performance Summary</h3>
                <p>Analysis based on your saved academic records.</p>
              </div>

              <div className="twin-academic-summary-grid">
                <div className="twin-academic-summary-card">
                  <span>Average Marks</span>
                  <h2>
                    {academic.average_marks != null
                      ? `${academic.average_marks}%`
                      : "N/A"}
                  </h2>
                </div>

                <div className="twin-academic-summary-card">
                  <span>Performance Status</span>
                  <h2>
                    {academic.performance_status || "Insufficient Data"}
                  </h2>
                </div>

                <div className="twin-academic-summary-card">
                  <span>Weak Subjects</span>
                  <h2>{academic.weak_subjects?.length || 0}</h2>
                </div>

                <div className="twin-academic-summary-card">
                  <span>Attendance Risks</span>
                  <h2>{academic.attendance_risks?.length || 0}</h2>
                </div>
              </div>
            </div>

            {/* SUBJECT PERFORMANCE CHARTS */}
            <div className="twin-academic-charts">
              <div className="twin-panel twin-chart-panel">
                <div className="twin-chart-heading">
                  <h3>Subject-wise Marks</h3>
                  <span>Marks out of 100</span>
                </div>

                {subjectChartData.some((subject) => subject.marks !== null) ? (
                  <div className="twin-chart-list">
                    {subjectChartData
                      .filter((subject) => subject.marks !== null)
                      .map((subject, index) => (
                        <div className="twin-chart-row" key={`marks-${index}`}>
                          <div className="twin-chart-label">
                            <span>{subject.name}</span>
                            <strong>{subject.marks}</strong>
                          </div>
                          <div className="twin-chart-track">
                            <div
                              className="twin-chart-fill twin-marks-fill"
                              style={{
                                width: `${Math.min(Math.max(subject.marks, 0), 100)}%`,
                              }}
                            />
                          </div>
                        </div>
                      ))}
                  </div>
                ) : (
                  <p className="twin-chart-empty">Add subject marks to see this chart.</p>
                )}
              </div>

              <div className="twin-panel twin-chart-panel">
                <div className="twin-chart-heading">
                  <h3>Subject-wise Attendance</h3>
                  <span>Attendance percentage</span>
                </div>

                {subjectChartData.some((subject) => subject.attendance !== null) ? (
                  <div className="twin-chart-list">
                    {subjectChartData
                      .filter((subject) => subject.attendance !== null)
                      .map((subject, index) => (
                        <div className="twin-chart-row" key={`attendance-${index}`}>
                          <div className="twin-chart-label">
                            <span>{subject.name}</span>
                            <strong>{subject.attendance}%</strong>
                          </div>
                          <div className="twin-chart-track">
                            <div
                              className="twin-chart-fill twin-attendance-fill"
                              style={{
                                width: `${Math.min(Math.max(subject.attendance, 0), 100)}%`,
                              }}
                            />
                          </div>
                        </div>
                      ))}
                  </div>
                ) : (
                  <p className="twin-chart-empty">Add attendance values to see this chart.</p>
                )}
              </div>
            </div>

            <div className="twin-detail-grid">

              <div className="twin-panel">
                <h3>Weak Subjects</h3>

                {academic.weak_subjects?.length ? (
                  academic.weak_subjects.map((subject, index) => (
                    <div className="twin-detail-item" key={index}>
                      <strong>{subject.subject}</strong>
                      <span>{subject.marks} marks</span>
                    </div>
                  ))
                ) : (
                  <p>No weak subjects identified.</p>
                )}
              </div>

              <div className="twin-panel">
                <h3>Strong Subjects</h3>

                {academic.strong_subjects?.length ? (
                  academic.strong_subjects.map((subject, index) => (
                    <div className="twin-detail-item" key={index}>
                      <strong>{subject.subject}</strong>
                      <span>{subject.marks} marks</span>
                    </div>
                  ))
                ) : (
                  <p>No strong subjects recorded yet.</p>
                )}
              </div>

              <div className="twin-panel">
                <h3>Attendance Risks</h3>

                {academic.attendance_risks?.length ? (
                  academic.attendance_risks.map((subject, index) => (
                    <div className="twin-detail-item" key={index}>
                      <strong>{subject.subject}</strong>
                      <span>{subject.attendance}%</span>
                    </div>
                  ))
                ) : (
                  <p>No attendance risks identified.</p>
                )}
              </div>

              <div className="twin-panel">
                <h3>Recommendations</h3>

                {academic.recommendations?.length ? (
                  academic.recommendations.map((item, index) => (
                    <p className="twin-recommendation" key={index}>
                      {item}
                    </p>
                  ))
                ) : (
                  <p>No recommendations available yet.</p>
                )}
              </div>

            </div>
          </section>
        )}

        {/* STUDY PLANNER */}
        {activeSection === "study" && (
          <section className="twin-detail-section">
            <p className="twin-eyebrow">STUDY PLANNER AGENT</p>
            <h2>Your Personalized Study Plan</h2>
            <p className="twin-study-description">
              Your plan is based on your saved subject marks, attendance,
              and pending tasks.
            </p>

            <div className="twin-study-summary">
              <div className="twin-study-summary-card">
                <span>Total Study Items</span>
                <h3>{studyPlan.total_items ?? studyPlan.study_plan?.length ?? 0}</h3>
              </div>
              <div className="twin-study-summary-card">
                <span>Suggested Study Time</span>
                <h3>{studyPlan.total_study_minutes ?? 0} mins</h3>
              </div>
              <div className="twin-study-summary-card">
                <span>High Priority</span>
                <h3>{studyPlan.high_priority_items ?? 0}</h3>
              </div>
            </div>

            <div className="twin-study-list">
              {studyPlan.study_plan?.length ? (
                studyPlan.study_plan.map((item, index) => (
                  <div
                    className="twin-study-card"
                    key={`${item.type || "study"}-${item.name || index}-${index}`}
                  >
                    <div className="twin-study-card-header">
                      <div>
                        <span className="twin-study-type">
                          {item.type || "Study"}
                        </span>
                        <h3>{item.name || "Study activity"}</h3>
                      </div>
                      <span
                        className={`twin-study-priority ${String(
                          item.priority || "Medium"
                        ).toLowerCase()}`}
                      >
                        {item.priority || "Medium"}
                      </span>
                    </div>

                    <p className="twin-study-reason">
                      {item.reason || "Recommended study activity."}
                    </p>

                    <div className="twin-study-duration">
                      <strong>Suggested duration:</strong>{" "}
                      {item.duration_minutes ?? 30} minutes
                    </div>

                    {item.suggested_action && (
                      <div className="twin-study-action">
                        <strong>What to do:</strong>
                        <p>{item.suggested_action}</p>
                      </div>
                    )}
                  </div>
                ))
              ) : (
                <div className="twin-empty">
                  No study plan was returned by the backend yet.
                  Add subject records or pending tasks, then refresh your dashboard.
                </div>
              )}
            </div>
          </section>
        )}

        {/* CAREER */}
        {activeSection === "career" && (
          <section className="twin-detail-section">
            <p className="twin-eyebrow">CAREER AGENT</p>
            <h2>Career Roadmap</h2>

            <div className="twin-career-header">
              <span>Target Career</span>
              <strong>
                {career.target_career ||
                  profile.career_goal ||
                  "Not specified"}
              </strong>
            </div>

            <div className="twin-detail-grid">

              <div className="twin-panel">
                <h3>Current Skills</h3>

                <div className="twin-tags">
                  {currentSkills.length ? (
                    currentSkills.map((skill, index) => (
                      <span key={index}>{skill}</span>
                    ))
                  ) : (
                    <p>No skills added yet.</p>
                  )}
                </div>
              </div>

              <div className="twin-panel">
                <h3>Missing Technical Skills</h3>

                <div className="twin-tags missing">
                  {missingSkills.length ? (
                    missingSkills.map((skill, index) => (
                      <span key={index}>{skill}</span>
                    ))
                  ) : (
                    <p>No major technical skill gaps identified.</p>
                  )}
                </div>
              </div>

              <div className="twin-panel">
                <h3>Matching O*NET Careers</h3>

                {career.career_matches?.length ? (
                  career.career_matches.map((item, index) => (
                    <div className="twin-detail-item" key={index}>
                      <strong>
                        {item.title || item.occupation || "Career match"}
                      </strong>
                      <span>{item.code || ""}</span>
                    </div>
                  ))
                ) : (
                  <p>No external career matches available.</p>
                )}
              </div>

              <div className="twin-panel">
                <h3>Workplace Skill Gaps</h3>

                {career.missing_workplace_skills?.length ? (
                  career.missing_workplace_skills.map((skill, index) => (
                    <div className="twin-detail-item" key={index}>
                      <strong>
                        {skill.name || skill.skill || skill.element_name}
                      </strong>
                      <span>
                        {skill.importance_score ?? skill.score ?? ""}
                      </span>
                    </div>
                  ))
                ) : (
                  <p>No workplace skill gaps available.</p>
                )}
              </div>

            </div>
          </section>
        )}

        {/* PROJECTS */}
        {activeSection === "projects" && (
          <section className="twin-detail-section">
            <p className="twin-eyebrow">PROJECT AGENT</p>
            <h2>Recommended Projects</h2>

            <div className="twin-project-grid">
              {projects.recommended_projects?.length ? (
                projects.recommended_projects.map((project, index) => (
                  <div className="twin-project-card" key={index}>
                    <span>
                      PROJECT {String(index + 1).padStart(2, "0")}
                    </span>
                    <h3>{project.project_name}</h3>
                    <p>{project.reason}</p>
                    <div className="twin-tech">
                      {project.technologies}
                    </div>
                  </div>
                ))
              ) : (
                <div className="twin-panel">
                  No project recommendations available.
                </div>
              )}
            </div>
          </section>
        )}

        {/* OPPORTUNITIES */}
        {activeSection === "opportunities" && (
          <section className="twin-detail-section">
            <p className="twin-eyebrow">OPPORTUNITY AGENT</p>
            <h2>Relevant Opportunities</h2>

            <div className="twin-opportunity-list">
              {opportunities.opportunities?.length ? (
                opportunities.opportunities.map((opportunity, index) => (
                  <div className="twin-opportunity" key={index}>
                    <div className="twin-opportunity-number">
                      {String(index + 1).padStart(2, "0")}
                    </div>

                    <div>
                      <span>{opportunity.type}</span>
                      <h3>{opportunity.title}</h3>
                      <p>{opportunity.reason}</p>
                    </div>

                    <strong>{opportunity.focus}</strong>
                  </div>
                ))
              ) : (
                <div className="twin-empty">
                  No opportunities available right now.
                </div>
              )}
            </div>
          </section>
        )}

        {/* DATA ENTRY */}
        {activeSection === "data" && (
          <section className="twin-detail-section">
            <p className="twin-eyebrow">PERSONAL ACADEMIC DATA</p>

            <h2>Manage Your Information</h2>

            <p className="twin-data-description">
              Add your academic performance, skills, projects,
              certifications and upcoming tasks.
            </p>

            {/* PROFILE FORM */}
            <div className="twin-panel twin-data-panel">
              <h3>Update Student Profile</h3>

              <form
                onSubmit={handleProfileSave}
                className="twin-data-form"
              >
                <label>Full Name</label>
                <input
                  type="text"
                  value={profileForm.name}
                  onChange={(e) =>
                    setProfileForm({
                      ...profileForm,
                      name: e.target.value,
                    })
                  }
                  required
                />

                <label>Branch</label>
                <input
                  type="text"
                  value={profileForm.branch}
                  onChange={(e) =>
                    setProfileForm({
                      ...profileForm,
                      branch: e.target.value,
                    })
                  }
                />

                <label>Current Semester</label>
                <input
                  type="number"
                  min="1"
                  max="12"
                  value={profileForm.semester}
                  onChange={(e) =>
                    setProfileForm({
                      ...profileForm,
                      semester: e.target.value,
                    })
                  }
                />

                <label>Current CGPA</label>
                <input
                  type="number"
                  min="0"
                  max="10"
                  step="0.01"
                  value={profileForm.cgpa}
                  onChange={(e) =>
                    setProfileForm({
                      ...profileForm,
                      cgpa: e.target.value,
                    })
                  }
                />

                <label>Career Goal</label>
                <select
                  value={profileForm.career_goal}
                  onChange={(e) =>
                    setProfileForm({
                      ...profileForm,
                      career_goal: e.target.value,
                    })
                  }
                >
                  <option value="">Select Career Goal</option>
                  <option value="AI/ML Engineer">AI/ML Engineer</option>
                  <option value="Data Scientist">Data Scientist</option>
                  <option value="Data Analyst">Data Analyst</option>
                  <option value="Software Engineer">Software Engineer</option>
                </select>

                <button type="submit" disabled={saving}>
                  {saving ? "Saving..." : "Update Profile"}
                </button>
              </form>

              {formMessage && (
                <p className="twin-form-success">{formMessage}</p>
              )}

              {formError && (
                <p className="twin-form-error">{formError}</p>
              )}
            </div>

            {/* ADD NEW INFORMATION */}
            <div className="twin-panel twin-data-panel">
              <h3>Add New Information</h3>

              <label className="twin-data-label">
                Select Information Type
              </label>

              <select
                className="twin-data-select"
                value={dataType}
                onChange={(e) => {
                  setDataType(e.target.value);
                  setFormMessage("");
                  setFormError("");
                }}
              >
                <option value="subject">Academic Subject</option>
                <option value="skill">Technical Skill</option>
                <option value="project">Project</option>
                <option value="certification">Certification</option>
                <option value="task">Task / Deadline</option>
              </select>

              <form
                onSubmit={handleEntrySave}
                className="twin-data-form"
              >
                {/* SUBJECT */}
                {dataType === "subject" && (
                  <>
                    <label>Subject Name</label>
                    <input
                      type="text"
                      placeholder="Example: Data Structures"
                      value={entryForm.subject_name}
                      onChange={(e) =>
                        setEntryForm({
                          ...entryForm,
                          subject_name: e.target.value,
                        })
                      }
                      required
                    />

                    <label>Marks (out of 100)</label>
                    <input
                      type="number"
                      min="0"
                      max="100"
                      value={entryForm.marks}
                      onChange={(e) =>
                        setEntryForm({
                          ...entryForm,
                          marks: e.target.value,
                        })
                      }
                    />

                    <label>Attendance (%)</label>
                    <input
                      type="number"
                      min="0"
                      max="100"
                      value={entryForm.attendance}
                      onChange={(e) =>
                        setEntryForm({
                          ...entryForm,
                          attendance: e.target.value,
                        })
                      }
                    />
                  </>
                )}

                {/* SKILL */}
                {dataType === "skill" && (
                  <>
                    <label>Skill Name</label>
                    <input
                      type="text"
                      placeholder="Example: Python"
                      value={entryForm.skill_name}
                      onChange={(e) =>
                        setEntryForm({
                          ...entryForm,
                          skill_name: e.target.value,
                        })
                      }
                      required
                    />

                    <label>Skill Level</label>
                    <select
                      value={entryForm.skill_level}
                      onChange={(e) =>
                        setEntryForm({
                          ...entryForm,
                          skill_level: e.target.value,
                        })
                      }
                    >
                      <option>Beginner</option>
                      <option>Intermediate</option>
                      <option>Advanced</option>
                    </select>
                  </>
                )}

                {/* PROJECT */}
                {dataType === "project" && (
                  <>
                    <label>Project Name</label>
                    <input
                      type="text"
                      placeholder="Example: Smart Academic Twin"
                      value={entryForm.project_name}
                      onChange={(e) =>
                        setEntryForm({
                          ...entryForm,
                          project_name: e.target.value,
                        })
                      }
                      required
                    />

                    <label>Technologies Used</label>
                    <input
                      type="text"
                      placeholder="Example: Python, React, FastAPI"
                      value={entryForm.technology}
                      onChange={(e) =>
                        setEntryForm({
                          ...entryForm,
                          technology: e.target.value,
                        })
                      }
                    />

                    <label>Project Status</label>
                    <select
                      value={entryForm.status}
                      onChange={(e) =>
                        setEntryForm({
                          ...entryForm,
                          status: e.target.value,
                        })
                      }
                    >
                      <option>In Progress</option>
                      <option>Completed</option>
                      <option>Planned</option>
                    </select>

                    <label>Description</label>
                    <textarea
                      placeholder="Briefly describe your project"
                      rows="3"
                      value={entryForm.description}
                      onChange={(e) =>
                        setEntryForm({
                          ...entryForm,
                          description: e.target.value,
                        })
                      }
                    />
                  </>
                )}

                {/* CERTIFICATION */}
                {dataType === "certification" && (
                  <>
                    <label>Certification Name</label>
                    <input
                      type="text"
                      placeholder="Example: Python Certification"
                      value={entryForm.certification_name}
                      onChange={(e) =>
                        setEntryForm({
                          ...entryForm,
                          certification_name: e.target.value,
                        })
                      }
                      required
                    />

                    <label>Provider</label>
                    <input
                      type="text"
                      placeholder="Example: NPTEL, Coursera"
                      value={entryForm.provider}
                      onChange={(e) =>
                        setEntryForm({
                          ...entryForm,
                          provider: e.target.value,
                        })
                      }
                    />

                    <label>Completion Status</label>
                    <select
                      value={entryForm.status}
                      onChange={(e) =>
                        setEntryForm({
                          ...entryForm,
                          status: e.target.value,
                        })
                      }
                    >
                      <option>In Progress</option>
                      <option>Completed</option>
                      <option>Planned</option>
                    </select>

                    <label>Completion Date</label>
                    <input
                      type="date"
                      value={entryForm.completion_date}
                      onChange={(e) =>
                        setEntryForm({
                          ...entryForm,
                          completion_date: e.target.value,
                        })
                      }
                    />
                  </>
                )}

                {/* TASK */}
                {dataType === "task" && (
                  <>
                    <label>Task Name</label>
                    <input
                      type="text"
                      placeholder="Example: Complete ML assignment"
                      value={entryForm.task_name}
                      onChange={(e) =>
                        setEntryForm({
                          ...entryForm,
                          task_name: e.target.value,
                        })
                      }
                      required
                    />

                    <label>Category</label>
                    <select
                      value={entryForm.category}
                      onChange={(e) =>
                        setEntryForm({
                          ...entryForm,
                          category: e.target.value,
                        })
                      }
                    >
                      <option>Academic</option>
                      <option>Project</option>
                      <option>Career</option>
                      <option>Personal</option>
                    </select>

                    <label>Deadline</label>
                    <input
                      type="date"
                      value={entryForm.deadline}
                      onChange={(e) =>
                        setEntryForm({
                          ...entryForm,
                          deadline: e.target.value,
                        })
                      }
                    />

                    <label>Priority</label>
                    <select
                      value={entryForm.priority}
                      onChange={(e) =>
                        setEntryForm({
                          ...entryForm,
                          priority: e.target.value,
                        })
                      }
                    >
                      <option>High</option>
                      <option>Medium</option>
                      <option>Low</option>
                    </select>
                  </>
                )}

                <button type="submit" disabled={saving}>
                  {saving ? "Saving..." : "Save Information"}
                </button>
              </form>

              {formMessage && (
                <p className="twin-form-success">{formMessage}</p>
              )}

              {formError && (
                <p className="twin-form-error">{formError}</p>
              )}
            </div>

            {/* SAVED RECORDS */}
            <div className="twin-panel twin-data-panel">
              <div className="twin-records-heading">
                <div>
                  <p className="twin-eyebrow">DATABASE</p>
                  <h3>My Saved Records</h3>
                </div>

                <button
                  type="button"
                  onClick={loadStudentData}
                  disabled={recordsLoading}
                >
                  {recordsLoading
                    ? "Refreshing..."
                    : "Refresh Records"}
                </button>
              </div>

              {recordsLoading ? (
                <p>Loading your saved records...</p>
              ) : (
                <>
                  {renderRecordGroup(
                    "Academic Subjects",
                    studentData.subjects,
                    "subject_id",
                    "subjects",
                    (item) => (
                      <>
                        <strong>{item.subject_name}</strong>
                        <p>
                          Marks: {item.marks ?? "Not entered"} / 100
                        </p>
                        <p>
                          Attendance: {item.attendance ?? "Not entered"}%
                        </p>
                      </>
                    ),
                    "No subjects added yet."
                  )}

                  {renderRecordGroup(
                    "Technical Skills",
                    studentData.skills,
                    "skill_id",
                    "skills",
                    (item) => (
                      <>
                        <strong>{item.skill_name}</strong>
                        <p>
                          Level: {item.skill_level || "Not specified"}
                        </p>
                      </>
                    ),
                    "No skills added yet."
                  )}

                  {renderRecordGroup(
                    "Projects",
                    studentData.projects,
                    "project_id",
                    "projects",
                    (item) => (
                      <>
                        <strong>{item.project_name}</strong>
                        <p>
                          Technology: {item.technology || "Not specified"}
                        </p>
                        <p>
                          Status: {item.status || "Not specified"}
                        </p>
                        {item.description && (
                          <p>{item.description}</p>
                        )}
                      </>
                    ),
                    "No projects added yet."
                  )}

                  {renderRecordGroup(
                    "Certifications",
                    studentData.certifications,
                    "certification_id",
                    "certifications",
                    (item) => (
                      <>
                        <strong>{item.certification_name}</strong>
                        <p>
                          Provider: {item.provider || "Not specified"}
                        </p>
                        <p>
                          Status: {item.status || "Not specified"}
                        </p>
                        <p>
                          Completion date: {
                            item.completion_date || "Not specified"
                          }
                        </p>
                      </>
                    ),
                    "No certifications added yet."
                  )}

                  {renderRecordGroup(
                    "Tasks",
                    studentData.tasks,
                    "task_id",
                    "tasks",
                    (item) => (
                      <>
                        <strong>{item.task_name}</strong>
                        <p>
                          Category: {item.category || "Not specified"}
                        </p>
                        <p>
                          Deadline: {item.deadline || "Not specified"}
                        </p>
                        <p>
                          Priority: {item.priority || "Not specified"}
                        </p>
                        <p>
                          Status: {item.status || "Pending"}
                        </p>
                      </>
                    ),
                    "No tasks added yet."
                  )}
                </>
              )}

              {formMessage && (
                <p className="twin-form-success">{formMessage}</p>
              )}

              {formError && (
                <p className="twin-form-error">{formError}</p>
              )}
            </div>
          </section>
        )}

      </main>

      {/* FOOTER */}
      <footer className="twin-footer">
        <span>Smart Academic Twin</span>
        <span>
          Multi-Agent Academic &amp; Career Intelligence
        </span>
      </footer>

    </div>
  );
}

export default Dashboard;
