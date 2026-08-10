"""
Admin Settings page for the Streamlit web dashboard.
Allows admins to manage roles, permissions, and user access.
"""

import streamlit as st
from shared.logger import get_logger

logger = get_logger(__name__)


def show_admin_page():
    """Display the admin settings page."""
    # Check if user is admin
    if not _check_admin_permission():
        st.error("You do not have permission to access this page.")
        return
    
    st.title("⚙️ Admin Settings")
    st.markdown("---")
    
    # Tab selection
    tab1, tab2, tab3 = st.tabs(["Users", "Roles", "Permissions"])
    
    with tab1:
        _show_users_tab()
    
    with tab2:
        _show_roles_tab()
    
    with tab3:
        _show_permissions_tab()


def _check_admin_permission() -> bool:
    """Check if current user has admin permission."""
    try:
        if "user" not in st.session_state:
            return False
        
        user = st.session_state.user
        if "web_engine" not in st.session_state:
            return False
        
        # Check if user has admin role
        # Fallback to user_level check
        if user.get('user_level') == 5:
            return True
        
        db_manager = st.session_state.web_engine.db_manager
        with db_manager.get_session() as session:
            from database.models import User
            db_user = session.query(User).filter_by(username=user.get('username')).first()
            return db_user.is_admin() if db_user else False
    except Exception as e:
        logger.error(f"Error checking admin permission: {e}")
        # Fallback to user_level check on error
        if user:
            return user.get('user_level') == 5
        return False


def _show_users_tab():
    """Display users management tab."""
    st.subheader("User Management")
    
    try:
        db_manager = st.session_state.web_engine.db_manager
        with db_manager.get_session() as session:
            from database.models import User, Role
            
            users = session.query(User).all()
            roles = session.query(Role).all()
            role_options = ["No Role"] + [r.role_name for r in roles]
            
            for user in users:
                with st.container():
                    col1, col2, col3, col4 = st.columns([2, 2, 2, 1])
                    
                    col1.write(f"**{user.username}**")
                    col2.write(user.full_name or "N/A")
                    
                    current_role = user.role.role_name if user.role else "No Role"
                    new_role = col3.selectbox(
                        "Role",
                        role_options,
                        index=role_options.index(current_role) if current_role in role_options else 0,
                        key=f"role_{user.user_id}",
                        label_visibility="collapsed"
                    )
                    
                    if col4.button("Save", key=f"save_{user.user_id}"):
                        if new_role == "No Role":
                            user.role_id = None
                        else:
                            role = session.query(Role).filter_by(role_name=new_role).first()
                            if role:
                                user.role_id = role.role_id
                        session.commit()
                        st.success(f"Updated role for {user.username}")
                        st.rerun()
                
                st.markdown("---")
    
    except Exception as e:
        logger.error(f"Error loading users: {e}")
        st.error(f"Error loading users: {str(e)}")


def _show_roles_tab():
    """Display roles management tab."""
    st.subheader("Role Management")
    
    try:
        db_manager = st.session_state.web_engine.db_manager
        with db_manager.get_session() as session:
            from database.models import Role
            
            roles = session.query(Role).all()
            
            for role in roles:
                with st.expander(f"{role.role_name} ({len(role.permissions)} permissions)"):
                    st.write(role.description or "No description")
                    
                    if role.is_system_role:
                        st.info("System role - cannot be modified")
                    else:
                        st.write("Role permissions:")
                        for perm in role.permissions:
                            st.write(f"- {perm.permission_name}: {perm.description or 'No description'}")
    
    except Exception as e:
        logger.error(f"Error loading roles: {e}")
        st.error(f"Error loading roles: {str(e)}")


def _show_permissions_tab():
    """Display permissions management tab."""
    st.subheader("Permission Management")
    
    try:
        db_manager = st.session_state.web_engine.db_manager
        with db_manager.get_session() as session:
            from database.models import Permission
            
            permissions = session.query(Permission).all()
            
            # Group by category
            categories = {}
            for perm in permissions:
                cat = perm.category or "Other"
                if cat not in categories:
                    categories[cat] = []
                categories[cat].append(perm)
            
            for category, perms in categories.items():
                st.markdown(f"### {category.upper()}")
                
                for perm in perms:
                    with st.container():
                        col1, col2 = st.columns([2, 3])
                        col1.write(f"**{perm.permission_name}**")
                        col2.write(perm.description or "No description")
                
                st.markdown("---")
    
    except Exception as e:
        logger.error(f"Error loading permissions: {e}")
        st.error(f"Error loading permissions: {str(e)}")
