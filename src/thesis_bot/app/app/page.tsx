import { CopilotChat } from "@copilotkit/react-core/v2";

export default function Home() {
  return (
    <main style={{ height: "100vh" }}>
      <CopilotChat
        labels={{ welcomeMessageText: "Ask me about your thesis!" }}
      />
    </main>
  );
}
