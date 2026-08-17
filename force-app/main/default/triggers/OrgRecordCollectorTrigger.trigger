trigger OrgRecordCollectorTrigger on Account (after insert, after update, after undelete) {
    BulkTriggerHandler.handleAccounts(Trigger.new);
}
