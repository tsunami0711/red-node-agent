import { BrowserRouter, Routes, Route } from "react-router-dom"
import { Layout } from "@/components/Layout"
import Chat from "./pages/Chat"
import Dashboard from "./pages/Dashboard"
import TechBlogList from "./pages/TechBlogList"
import HotTopicsList from "./pages/HotTopicsList"
import Keywords from "./pages/Keywords"

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<Layout />}>
          <Route path="/" element={<Chat />} />
          <Route path="/dashboard" element={<Dashboard />} />
          <Route path="/tech-blog" element={<TechBlogList />} />
          <Route path="/hot-topics" element={<HotTopicsList />} />
          <Route path="/keywords" element={<Keywords />} />
        </Route>
      </Routes>
    </BrowserRouter>
  )
}