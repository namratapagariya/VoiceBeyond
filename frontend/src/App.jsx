// Why: the route table. Future modules plug in under /learn/:path/...
import { Navigate, Route, Routes } from "react-router-dom";
import Login from "./pages/Login";
import ChoosePath from "./pages/ChoosePath";
import Onboarding from "./pages/Onboarding";
import Learn from "./pages/Learn";
import ProtectedRoute from "./auth/ProtectedRoute";
import PathRoute from "./auth/PathRoute";
import OnboardingGate from "./auth/OnboardingGate";
import { useAuth } from "./auth/AuthContext";

// "/" decides where a logged-in user goes: their path, or the choice page.
function RootRedirect() {
  const { user } = useAuth();
  return <Navigate to={user.path ? `/learn/${user.path}` : "/choose-path"} replace />;
}

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />

      {/* everything below needs a logged-in user */}
      <Route element={<ProtectedRoute />}>
        <Route path="/" element={<RootRedirect />} />
        <Route path="/choose-path" element={<ChoosePath />} />
        <Route path="/onboarding" element={<Onboarding />} />

        {/* one component serves both paths; :path is "parent" or "self" */}
        <Route path="/learn/:path" element={<PathRoute />}>
          <Route element={<OnboardingGate />}>
            <Route index element={<Learn />} />
            {/* later: <Route path="modules/:id" ... />, <Route path="topics/:id" ... /> */}
          </Route>
        </Route>
      </Route>

      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}