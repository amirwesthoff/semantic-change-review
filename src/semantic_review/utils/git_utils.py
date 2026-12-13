"""Git utility functions for revision comparison."""

from typing import Tuple, Optional, List
from pathlib import Path
import subprocess
import tempfile
from .rdf_utils import load_graphs_from_directory, merge_graphs
from rdflib import Graph


def is_git_repository(path: str | Path = ".") -> bool:
    """Check if a directory is a Git repository.
    
    Args:
        path: Directory path
        
    Returns:
        True if directory is a Git repository
    """
    path = Path(path)
    try:
        subprocess.run(
            ["git", "-C", str(path), "rev-parse", "--git-dir"],
            check=True,
            capture_output=True,
            timeout=5
        )
        return True
    except (subprocess.CalledProcessError, FileNotFoundError, subprocess.TimeoutExpired):
        return False


def get_git_revision_hash(revision: str = "HEAD", repo_path: str | Path = ".") -> str:
    """Get the full commit hash for a Git revision.
    
    Args:
        revision: Git revision reference (commit hash, branch, tag, etc.)
        repo_path: Repository path
        
    Returns:
        Full commit hash
        
    Raises:
        RuntimeError: If revision does not exist or Git command fails
    """
    try:
        result = subprocess.run(
            ["git", "-C", str(repo_path), "rev-parse", revision],
            check=True,
            capture_output=True,
            text=True,
            timeout=10
        )
        return result.stdout.strip()
    except subprocess.CalledProcessError:
        raise RuntimeError(f"Git revision not found: {revision}")
    except (FileNotFoundError, subprocess.TimeoutExpired) as e:
        raise RuntimeError(f"Git command failed: {e}")


def get_files_at_revision(
    patterns: List[str],
    revision: str = "HEAD",
    repo_path: str | Path = "."
) -> Tuple[str, List[str]]:
    """Get file contents at a specific Git revision.
    
    Args:
        patterns: List of file patterns (glob patterns)
        revision: Git revision reference
        repo_path: Repository path
        
    Returns:
        Tuple of (temp_dir_path, list_of_file_paths)
        
    Raises:
        RuntimeError: If revision does not exist or Git command fails
    """
    repo_path = Path(repo_path)
    temp_dir = tempfile.mkdtemp(prefix="git-revision-")
    temp_path = Path(temp_dir)
    
    try:
        # Verify revision exists
        get_git_revision_hash(revision, repo_path)
        
        for pattern in patterns:
            try:
                # Get list of files matching pattern at revision
                result = subprocess.run(
                    ["git", "-C", str(repo_path), "ls-tree", "-r", "--name-only", revision, "--", pattern],
                    check=False,
                    capture_output=True,
                    text=True,
                    timeout=10
                )
                
                for file in result.stdout.strip().split("\n"):
                    if not file:
                        continue
                    
                    # Create directory structure
                    file_path = temp_path / file
                    file_path.parent.mkdir(parents=True, exist_ok=True)
                    
                    # Get file content
                    content_result = subprocess.run(
                        ["git", "-C", str(repo_path), "show", f"{revision}:{file}"],
                        check=True,
                        capture_output=True,
                        timeout=10
                    )
                    
                    file_path.write_bytes(content_result.stdout)
            
            except subprocess.TimeoutExpired:
                raise RuntimeError(f"Git command timeout for pattern: {pattern}")
            except subprocess.CalledProcessError as e:
                # Pattern may not match any files, continue
                continue
        
        # Return list of extracted files
        extracted_files = list(temp_path.glob("**/*"))
        extracted_files = [str(f.relative_to(temp_path)) for f in extracted_files if f.is_file()]
        
        return str(temp_dir), extracted_files
    
    except Exception as e:
        # Clean up temp directory on error
        import shutil
        try:
            shutil.rmtree(temp_dir)
        except:
            pass
        raise RuntimeError(f"Failed to get files at revision {revision}: {e}")


def compare_git_revisions(
    revision1: str,
    revision2: str,
    file_patterns: List[str],
    repo_path: str | Path = "."
) -> Tuple[Graph, Graph]:
    """Compare RDF graphs from two Git revisions.
    
    Args:
        revision1: First Git revision reference
        revision2: Second Git revision reference
        file_patterns: List of file glob patterns to include
        repo_path: Repository path
        
    Returns:
        Tuple of (graph1, graph2)
        
    Raises:
        RuntimeError: If revisions don't exist or files cannot be loaded
    """
    temp_dir1, files1 = get_files_at_revision(file_patterns, revision1, repo_path)
    temp_dir2, files2 = get_files_at_revision(file_patterns, revision2, repo_path)
    
    try:
        graph1 = load_graphs_from_directory(temp_dir1)
        graph2 = load_graphs_from_directory(temp_dir2)
        return graph1, graph2
    finally:
        # Clean up temp directories
        import shutil
        try:
            shutil.rmtree(temp_dir1)
            shutil.rmtree(temp_dir2)
        except:
            pass
