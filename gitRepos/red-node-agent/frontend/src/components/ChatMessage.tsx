import { Card } from "@/components/ui/card"

interface ChatMessageProps {
  role: "user" | "assistant"
  content: string
}

export function ChatMessage({ role, content }: ChatMessageProps) {
  return (
    <Card className={`p-4 ${role === "user" ? "bg-primary text-primary-foreground" : "bg-muted"}`}>
      <p className="whitespace-pre-wrap">{content}</p>
    </Card>
  )
}