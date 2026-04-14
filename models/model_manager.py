from openai import OpenAI


class ModelManager:
    def __init__(self, model_configs):
        self.model_configs = model_configs
        self.current_model = "deepseek-chat"  # 默认模型
        self.model_loading = False

    def get_client(self, model):
        """根据模型名称获取对应的客户端"""
        config = self.model_configs.get(model, self.model_configs["deepseek-chat"])
        return OpenAI(
            base_url=config["base_url"],
            api_key=config["api_key"],
        )
    
    def get_api_model_name(self, model):
        """获取API调用时使用的实际模型名称"""
        config = self.model_configs.get(model, self.model_configs["deepseek-chat"])
        return config.get("api_model_name", model)

    def get_available_models(self):
        """获取可用模型列表"""
        models_list = []
        for model_id, config in self.model_configs.items():
            models_list.append({
                "id": model_id,
                "name": config["display_name"],
                "supports_images": config["supports_images"],
                "api_model_name": config.get("api_model_name", model_id)
            })
        return models_list

    def switch_model(self, new_model):
        """切换模型"""
        if new_model not in self.model_configs:
            raise ValueError("无效的模型")

        if new_model == self.current_model:
            return False, "模型未改变"

        if self.model_loading:
            raise RuntimeError("模型正在切换中，请稍后再试")

        try:
            self.model_loading = True
            # 模拟切换延迟
            import time
            time.sleep(2)
            self.current_model = new_model
            return True, f"已切换到模型: {new_model}"
        finally:
            self.model_loading = False