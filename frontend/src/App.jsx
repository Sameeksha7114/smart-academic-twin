import { useState } from "react";
import {
  registerStudent,
  loginStudent,
} from "./api";
import Dashboard from "./Dashboard";

function App() {

  const [isLogin, setIsLogin] = useState(true);

  const [studentId, setStudentId] = useState(null);

  const [loading, setLoading] = useState(false);

  const [formData, setFormData] = useState({
    name: "",
    email: "",
    password: "",
  });


  const handleChange = (event) => {

    setFormData({
      ...formData,
      [event.target.name]: event.target.value,
    });

  };


  const handleSubmit = async (event) => {

    event.preventDefault();

    try {

      setLoading(true);


      // =================================
      // LOGIN
      // =================================

      if (isLogin) {

        const result = await loginStudent(
          formData.email,
          formData.password
        );

        setStudentId(result.student_id);

        return;
      }


      // =================================
      // REGISTER
      // =================================

      const student = await registerStudent({

        name: formData.name,

        email: formData.email,

        password: formData.password,

        branch: "CSE",

        semester: 5,

        cgpa: 0,

        career_goal: "AI/ML Engineer",

      });


      setStudentId(
        student.student_id
      );

    }

    catch (error) {

      alert(error.message);

    }

    finally {

      setLoading(false);

    }

  };


  const handleLogout = () => {

    setStudentId(null);

    setIsLogin(true);

    setFormData({
      name: "",
      email: "",
      password: "",
    });

  };


  // =================================
  // DASHBOARD
  // =================================

  if (studentId) {

    return (
      <Dashboard
        studentId={studentId}
        onLogout={handleLogout}
      />
    );

  }


  // =================================
  // LOGIN / REGISTER
  // =================================

  return (

    <div className="app-container">

      <div className="auth-card">


        {/* BRAND */}

        <div className="logo-section">

          <h1>
            Smart Academic Twin
          </h1>

          <p>
            Your AI-powered academic and
            career planning assistant
          </p>

        </div>


        {/* FORM */}

        <div className="form-section">

          <h2>

            {isLogin
              ? "Welcome Back"
              : "Create Your Account"}

          </h2>


          <p className="subtitle">

            {isLogin
              ? "Login to continue to your academic dashboard"
              : "Create an account to start your academic journey"}

          </p>


          <form
            onSubmit={handleSubmit}
          >


            {/* NAME */}

            {!isLogin && (

              <div className="input-group">

                <label>
                  Name
                </label>

                <input
                  type="text"
                  name="name"
                  placeholder="Enter your name"
                  value={formData.name}
                  onChange={handleChange}
                  required
                />

              </div>

            )}


            {/* EMAIL */}

            <div className="input-group">

              <label>
                Email
              </label>

              <input
                type="email"
                name="email"
                placeholder="Enter your email"
                value={formData.email}
                onChange={handleChange}
                required
              />

            </div>


            {/* PASSWORD */}

            <div className="input-group">

              <label>
                Password
              </label>

              <input
                type="password"
                name="password"
                placeholder="Enter your password"
                value={formData.password}
                onChange={handleChange}
                required
              />

            </div>


            {/* BUTTON */}

            <button
              type="submit"
              className="auth-button"
              disabled={loading}
            >

              {loading
                ? "Please wait..."
                : isLogin
                  ? "Login"
                  : "Create Account"}

            </button>

          </form>


          {/* SWITCH */}

          <div className="switch-section">

            {isLogin
              ? "Don't have an account?"
              : "Already have an account?"}


            <button
              type="button"
              className="switch-button"

              onClick={() => {

                setIsLogin(!isLogin);

                setFormData({
                  name: "",
                  email: "",
                  password: "",
                });

              }}
            >

              {isLogin
                ? "Register"
                : "Login"}

            </button>

          </div>

        </div>

      </div>

    </div>

  );

}

export default App;