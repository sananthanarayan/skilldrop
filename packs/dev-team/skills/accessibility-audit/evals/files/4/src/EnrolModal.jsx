import React, { useState } from "react";
import "./enrol.css";
import divider from "./assets/divider.svg";
import warn from "./assets/warn.svg";

export default function EnrolModal({ course, onClose, onConfirm }) {
  const [studentId, setStudentId] = useState("");
  const [stream, setStream] = useState(null);
  const [open, setOpen] = useState(false);
  const [error, setError] = useState(false);

  const streams = ["Monday 9am lab", "Wednesday 2pm lab", "Friday 11am lab"];

  function submit() {
    if (!/^\d{8}$/.test(studentId) || !stream) {
      setError(true);
      return;
    }
    onConfirm({ studentId, stream });
  }

  return (
    <div className="overlay">
      <div className="modal">
        <div className="modal-title">Enrol in {course.code}</div>
        <span className="close" onClick={onClose}>✕</span>
        <img src={divider} alt="" />

        <p className="hint">Enrolment for this course closes on 12 February.</p>

        <input
          className={error ? "field field-error" : "field"}
          placeholder="Student ID"
          value={studentId}
          onChange={(e) => setStudentId(e.target.value)}
        />

        <div className="select" onClick={() => setOpen(!open)}>
          {stream || "Choose a lab stream"}
        </div>
        {open && (
          <div className="options">
            {streams.map((s) => (
              <div
                key={s}
                className="option"
                onClick={() => {
                  setStream(s);
                  setOpen(false);
                }}
              >
                {s}
              </div>
            ))}
          </div>
        )}

        {error && <img src={warn} alt="warn.svg" className="warn-icon" />}

        <div className="actions">
          <button className="btn-secondary" onClick={onClose}>Cancel</button>
          <button className="btn-primary" onClick={submit}>Confirm enrolment</button>
        </div>
      </div>
    </div>
  );
}
