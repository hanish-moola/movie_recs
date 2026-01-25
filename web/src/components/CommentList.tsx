import { useState, useEffect, useCallback } from "react";
import { useAuth } from "../context/AuthContext";
import { getMovieComments, deleteComment, updateComment } from "../api/comments";
import { Comment } from "../types";

interface CommentListProps {
  movieId: string;
  refreshKey?: number;
}

export default function CommentList({ movieId, refreshKey }: CommentListProps) {
  const { user } = useAuth();
  const [comments, setComments] = useState<Comment[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [editingId, setEditingId] = useState<number | null>(null);
  const [editText, setEditText] = useState("");

  const loadComments = useCallback(async () => {
    setIsLoading(true);
    setError(null);
    try {
      const response = await getMovieComments(movieId);
      setComments(response.items);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load comments");
    } finally {
      setIsLoading(false);
    }
  }, [movieId]);

  useEffect(() => {
    loadComments();
  }, [loadComments, refreshKey]);

  const handleDelete = async (commentId: number) => {
    if (!confirm("Are you sure you want to delete this comment?")) return;

    try {
      await deleteComment(commentId);
      setComments((prev) => prev.filter((c) => c.id !== commentId));
    } catch (err) {
      alert(err instanceof Error ? err.message : "Failed to delete comment");
    }
  };

  const handleEdit = (comment: Comment) => {
    setEditingId(comment.id);
    setEditText(comment.text);
  };

  const handleSaveEdit = async (commentId: number) => {
    if (!editText.trim()) return;

    try {
      const updated = await updateComment(commentId, editText.trim());
      setComments((prev) =>
        prev.map((c) => (c.id === commentId ? updated : c))
      );
      setEditingId(null);
      setEditText("");
    } catch (err) {
      alert(err instanceof Error ? err.message : "Failed to update comment");
    }
  };

  const handleCancelEdit = () => {
    setEditingId(null);
    setEditText("");
  };

  const formatDate = (dateString: string) => {
    const date = new Date(dateString);
    return date.toLocaleDateString("en-US", {
      year: "numeric",
      month: "short",
      day: "numeric",
    });
  };

  if (isLoading) {
    return <div className="comments-loading">Loading comments...</div>;
  }

  if (error) {
    return (
      <div className="comments-error">
        <p>{error}</p>
        <button onClick={loadComments}>Try again</button>
      </div>
    );
  }

  if (comments.length === 0) {
    return (
      <div className="comments-empty">
        No comments yet. Be the first to share your thoughts!
      </div>
    );
  }

  return (
    <div className="comments-list">
      {comments.map((comment) => (
        <div key={comment.id} className="comment">
          <div className="comment-header">
            <span className="comment-author">{comment.username}</span>
            <span className="comment-date">{formatDate(comment.created_at)}</span>
          </div>
          {editingId === comment.id ? (
            <div className="comment-edit">
              <textarea
                className="comment-edit-input"
                value={editText}
                onChange={(e) => setEditText(e.target.value)}
                rows={3}
              />
              <div className="comment-edit-actions">
                <button
                  className="comment-save"
                  onClick={() => handleSaveEdit(comment.id)}
                  disabled={!editText.trim()}
                >
                  Save
                </button>
                <button className="comment-cancel" onClick={handleCancelEdit}>
                  Cancel
                </button>
              </div>
            </div>
          ) : (
            <>
              <p className="comment-text">{comment.text}</p>
              {user && user.id === comment.user_id && (
                <div className="comment-actions">
                  <button
                    className="comment-edit-btn"
                    onClick={() => handleEdit(comment)}
                  >
                    Edit
                  </button>
                  <button
                    className="comment-delete-btn"
                    onClick={() => handleDelete(comment.id)}
                  >
                    Delete
                  </button>
                </div>
              )}
            </>
          )}
        </div>
      ))}
    </div>
  );
}
