frappe.listview_settings["Item"] = {
onload : function (listview) {
    listview.page.add_actions_menu_item(__("Send Mail"), async function(){
        const docnames = listview.get_checked_items(true).map(docname => docname.toString())
        let attachment_list = await frappe.db.get_list("File",{filters:{"attached_to_name":["in",docnames]},fields :["file_name", "file_url","is_private","name"]})
        let files_data = attachment_list.map(file => ({
            ...file,
            file_url: file.file_url.startsWith('http://') || file.file_url.startsWith('https://') ? file.file_url : `${window.origin}${file.file_url}`
        }));
        let communication = new frappe.views.CommunicationComposer();
        communication.attachments = files_data
        communication.setup_attach()
    }
    )
}

}
