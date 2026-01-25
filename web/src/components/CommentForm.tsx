import { useState } from "react";
import { Link } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { createComment } from "../api/comments";
import { trackEvent } from "../utils/analytics";

interface CommentFormProps {
  movieId: string;
  onCommentAdded?: () => void;
}

export default function CommentForm({
  movieId,
  onCommentAdded,
}: CommentFormProps) {
  const { isAuthenticated } = useAuth();
  const [text, setText] = useState("");
  const [isPublic, setIsPublic] = useState(true);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    if (!text.trim() || isSubmitting) return;

    setIsSubmitting(true);
    setError(null);

    try {
      await createComment(movieId, text.trim(), isPublic);
      trackEvent({
        name: "comment_add",
        payload: { movieId, isPublic },
      });
      setText("");
      setIsPublic(true);
      onCommentAdded?.();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to post comment");
    } finally {
      setIsSubmitting(false);
    }
  };

  if (!isAuthenticated) {
    return (
      <div className="comment-form">
        <Link to="/login" className="link">
          Sign in to leave a comment
        </Link>
      </div>
    );
  }

  return (
    <form className="comment-form" onSubmit={handleSubmit}>
      <textarea
        className="comment-input"
        placeholder="Share your thoughts about this movie..."
        value={text}
        onChange={(e) => setText(e.target.value)}
        maxLength={2000}
        rows={3}
        disabled={isSubmitting}
      />
      <div className="comment-form-footer">
        <label className="comment-visibility">
          <input
            type="checkbox"
            checked={isPublic}
            onChange={(e) => setIsPublic(e.target.checked)}
            disabled={isSubmitting}
          />
          <span>Public comment</span>
        </label>
        <button
          type="submit"
          className="comment-submit"
          disabled={!text.trim() || isSubmitting}
        >
          {isSubmitting ? "Posting..." : "Post Comment"}
        </button>
      </div>
      {error && <p className="comment-error">{error}</p>}
    </form>
  );
}
