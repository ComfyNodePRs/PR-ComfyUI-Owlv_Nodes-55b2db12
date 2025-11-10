// web/save_image_dir.js
import { app } from "/scripts/app.js";
import { api } from "/scripts/api.js";

function injectOwlVWidgets(node) {
    if (node.type !== "SaveImageDir") return;
    if (node.widgets?.find(w => w.name === "subfolder_picker")) return; // 防重复

    // 🔍 必须找到 Python 定义的 'subfolder' 输入框
    const subfolderWidget = node.widgets?.find(w => w.name === "subfolder");
    if (!subfolderWidget) {
        console.error("[OwlV] 'subfolder' widget not found. Make sure it exists in INPUT_TYPES.");
        return;
    }

    // 创建 picker，默认为空
    const picker = node.addWidget("combo", "Subfolder", "", function () {
        // 用户从下拉选了 → 写入 subfolder
        subfolderWidget.value = this.value;
        app.graph.setDirtyCanvas(true, true);
    }, {
        values: [""],
    });
    picker.name = "subfolder_picker"; // 保持你的命名习惯

    // 刷新函数：更新选项，并根据当前 subfolder 值决定是否选中
    const refreshFolders = async () => {
        try {
            const res = await api.fetchApi("/owlv/list_subfolders");
            const data = await res.json();
            if (data?.folders && Array.isArray(data.folders)) {
                const validOptions = ["", ...data.folders];
                picker.options.values = validOptions;

                // 同步逻辑：仅当 subfolder 的值在选项中时，picker 才显示它；否则清空
                if (validOptions.includes(subfolderWidget.value)) {
                    picker.value = subfolderWidget.value;
                } else {
                    picker.value = ""; // 清除残留显示（如输入了新建文件夹）
                }

                app.graph.setDirtyCanvas(true, true);
            }
        } catch (e) {
            console.error("[OwlV] Failed to load folders:", e);
        }
    };

    // 监听 subfolder 手动输入
    const originalCallback = subfolderWidget.callback;
    subfolderWidget.callback = function () {
        // 获取当前有效选项集合
        const validSet = new Set(picker.options.values);
        // 如果输入值在有效选项中 → picker 显示它；否则清空
        if (validSet.has(this.value)) {
            picker.value = this.value;
        } else {
            picker.value = ""; // 新建文件夹或无效路径 → picker 清空
        }

        if (originalCallback) originalCallback.call(this);
        app.graph.setDirtyCanvas(true, true);
    };

    // 刷新按钮
    const btn = node.addWidget("button", "🔄 Refresh Folders", null, refreshFolders);

    // 自动刷新一次（延迟确保 API 就绪）
    setTimeout(refreshFolders, 300);

    // 调整节点大小
    node.setSize([node.size[0], node.computeSize()[1]]);
}

// 监听新节点创建
const originalCreateNode = app.createNode;
app.createNode = function(type) {
    const node = originalCreateNode.apply(this, arguments);
    if (type === "SaveImageDir") {
        setTimeout(() => {
            injectOwlVWidgets(node);
        }, 100);
    }
    return node;
};

// 兼容页面加载时已存在的节点
setTimeout(() => {
    app.graph?.nodes?.forEach(node => {
        if (node.type === "SaveImageDir" && !node.widgets.find(w => w.name === "subfolder_picker")) {
            injectOwlVWidgets(node);
        }
    });
}, 2000);